"""Tests for habit CRUD, validation, pagination, and Celery tasks."""

from datetime import timedelta
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from habits.models import Habit
from habits.tasks import reminder_is_due, send_habit_reminders
from users.models import User


class HabitApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="user@example.com",
            password="StrongPass123!",
            telegram_chat_id="111",
        )
        self.other = User.objects.create_user(
            email="other@example.com",
            password="StrongPass123!",
            telegram_chat_id="222",
        )
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def payload(self, **overrides):
        data = {
            "place": "Дом",
            "time": "08:00:00",
            "action": "Выпить стакан воды",
            "is_pleasant": False,
            "periodicity": 1,
            "reward": "Послушать любимую песню",
            "duration": 60,
            "is_public": False,
        }
        data.update(overrides)
        return data

    def create_habit(self, user=None, **overrides):
        data = self.payload(**overrides)
        return Habit.objects.create(user=user or self.user, **data)

    def test_create_and_list_only_own_habits(self):
        response = self.client.post(
            reverse("habits:habit-list"),
            self.payload(),
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.create_habit(user=self.other, action="Чужая привычка")

        response = self.client.get(reverse("habits:habit-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["user"]["id"], self.user.pk)

    def test_limit_offset_pagination_returns_five_items(self):
        for index in range(6):
            self.create_habit(action=f"Привычка {index}")

        first_page = self.client.get(
            reverse("habits:habit-list"),
            {"limit": 5, "offset": 0},
        )
        second_page = self.client.get(
            reverse("habits:habit-list"),
            {"limit": 5, "offset": 5},
        )
        self.assertEqual(first_page.data["count"], 6)
        self.assertEqual(len(first_page.data["results"]), 5)
        self.assertEqual(len(second_page.data["results"]), 1)

    def test_public_list_contains_only_public_habits(self):
        public = self.create_habit(
            user=self.other,
            action="Публичная",
            is_public=True,
        )
        self.create_habit(user=self.other, action="Приватная", is_public=False)

        response = self.client.get(reverse("habits:habit-public"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], public.pk)

    def test_user_cannot_access_other_users_habit(self):
        habit = self.create_habit(user=self.other)
        detail_url = reverse("habits:habit-detail", args=(habit.pk,))

        self.assertEqual(
            self.client.get(detail_url).status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(
            self.client.patch(
                detail_url,
                {"action": "Попытка изменения"},
                format="json",
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(
            self.client.delete(detail_url).status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_reward_and_related_habit_are_mutually_exclusive(self):
        pleasant = self.create_habit(
            action="Принять ванну",
            is_pleasant=True,
            reward="",
        )
        response = self.client.post(
            reverse("habits:habit-list"),
            self.payload(related_habit=pleasant.pk),
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duration_cannot_exceed_120_seconds(self):
        response = self.client.post(
            reverse("habits:habit-list"),
            self.payload(duration=121),
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_related_habit_must_be_pleasant(self):
        useful = self.create_habit(reward="")
        response = self.client.post(
            reverse("habits:habit-list"),
            self.payload(reward="", related_habit=useful.pk),
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_pleasant_habit_cannot_have_reward(self):
        response = self.client.post(
            reverse("habits:habit-list"),
            self.payload(is_pleasant=True),
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_periodicity_must_be_from_one_to_seven(self):
        low = self.client.post(
            reverse("habits:habit-list"),
            self.payload(periodicity=0),
            format="json",
        )
        high = self.client.post(
            reverse("habits:habit-list"),
            self.payload(periodicity=8),
            format="json",
        )
        self.assertEqual(low.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(high.status_code, status.HTTP_400_BAD_REQUEST)

    def test_model_validation_rejects_invalid_pleasant_habit(self):
        habit = Habit(
            user=self.user,
            place="Дом",
            time="08:00",
            action="Отдых",
            is_pleasant=True,
            reward="Конфета",
            duration=30,
        )
        with self.assertRaises(ValidationError):
            habit.full_clean()


class HabitTaskTests(TestCase):
    def setUp(self):
        self.now = timezone.localtime().replace(second=0, microsecond=0)
        self.user = User.objects.create_user(
            email="telegram@example.com",
            password="StrongPass123!",
            telegram_chat_id="999",
        )

    def create_due_habit(self, **overrides):
        data = {
            "user": self.user,
            "place": "Парк",
            "time": self.now.time(),
            "action": "Пройти вокруг квартала",
            "periodicity": 1,
            "reward": "Десерт",
            "duration": 120,
        }
        data.update(overrides)
        return Habit.objects.create(**data)

    @patch("habits.tasks.send_telegram_message", return_value=True)
    def test_task_sends_due_reminder_and_updates_timestamp(self, mocked_send):
        habit = self.create_due_habit()
        result = send_habit_reminders()

        self.assertEqual(result, 1)
        mocked_send.assert_called_once()
        habit.refresh_from_db()
        self.assertIsNotNone(habit.last_notified_at)

    @patch("habits.tasks.send_telegram_message", return_value=True)
    def test_task_skips_habit_not_due_by_periodicity(self, mocked_send):
        habit = self.create_due_habit(last_notified_at=self.now - timedelta(hours=1))
        result = send_habit_reminders()

        self.assertEqual(result, 0)
        mocked_send.assert_not_called()
        self.assertFalse(reminder_is_due(habit, self.now))

    @patch("habits.tasks.send_telegram_message", side_effect=RuntimeError("API error"))
    def test_task_handles_telegram_failure(self, mocked_send):
        habit = self.create_due_habit()
        with self.assertLogs("habits.tasks", level="ERROR"):
            result = send_habit_reminders()

        self.assertEqual(result, 0)
        habit.refresh_from_db()
        self.assertIsNone(habit.last_notified_at)
        mocked_send.assert_called_once()

    @override_settings(TELEGRAM_BOT_TOKEN="")
    def test_task_ignores_user_without_chat_id(self):
        self.user.telegram_chat_id = ""
        self.user.save(update_fields=("telegram_chat_id",))
        self.create_due_habit()
        self.assertEqual(send_habit_reminders(), 0)
