"""Habit model."""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from habits.validators import validate_habit_constraints


class Habit(models.Model):
    """A useful or pleasant habit owned by a user."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="Пользователь",
    )
    place = models.CharField(max_length=255, verbose_name="Место")
    time = models.TimeField(verbose_name="Время")
    action = models.CharField(max_length=255, verbose_name="Действие")
    is_pleasant = models.BooleanField(
        default=False,
        verbose_name="Приятная привычка",
    )
    related_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        related_name="linked_habits",
        null=True,
        blank=True,
        verbose_name="Связанная привычка",
    )
    periodicity = models.PositiveSmallIntegerField(
        default=1,
        validators=(MinValueValidator(1), MaxValueValidator(7)),
        verbose_name="Периодичность в днях",
    )
    reward = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Вознаграждение",
    )
    duration = models.PositiveSmallIntegerField(
        validators=(MinValueValidator(1), MaxValueValidator(120)),
        verbose_name="Время выполнения в секундах",
    )
    is_public = models.BooleanField(default=False, verbose_name="Публичная")
    last_notified_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Последнее напоминание",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("time", "pk")
        verbose_name = "привычка"
        verbose_name_plural = "привычки"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(duration__gte=1, duration__lte=120),
                name="habit_duration_between_1_and_120",
            ),
            models.CheckConstraint(
                condition=models.Q(periodicity__gte=1, periodicity__lte=7),
                name="habit_periodicity_between_1_and_7",
            ),
        ]

    def clean(self) -> None:
        super().clean()
        try:
            validate_habit_constraints(
                is_pleasant=self.is_pleasant,
                related_habit=self.related_habit,
                reward=self.reward,
                user=self.user if self.user_id else None,
                habit_id=self.pk,
            )
        except ValidationError:
            raise

    def __str__(self) -> str:
        return f"{self.action} в {self.time:%H:%M} — {self.place}"
