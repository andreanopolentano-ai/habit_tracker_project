"""Celery tasks that send scheduled habit reminders."""

import logging
from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from habits.models import Habit
from telegram_bot.services import build_habit_message, send_telegram_message

logger = logging.getLogger(__name__)


def reminder_is_due(habit: Habit, now) -> bool:
    """Return True when the habit has not been notified in its period."""

    if habit.last_notified_at is None:
        return True
    last_date = timezone.localtime(habit.last_notified_at).date()
    return last_date <= now.date() - timedelta(days=habit.periodicity)


@shared_task(name="habits.tasks.send_habit_reminders")
def send_habit_reminders() -> int:
    """Send Telegram reminders for habits scheduled for the current minute."""

    now = timezone.localtime().replace(second=0, microsecond=0)
    habits = (
        Habit.objects.filter(
            user__is_active=True,
            time__hour=now.hour,
            time__minute=now.minute,
        )
        .exclude(user__telegram_chat_id="")
        .select_related("user", "related_habit")
    )

    sent_ids: list[int] = []
    for habit in habits.iterator():
        if not reminder_is_due(habit, now):
            continue
        message = build_habit_message(habit)
        try:
            sent = send_telegram_message(
                chat_id=habit.user.telegram_chat_id,
                text=message,
            )
        except Exception:
            logger.exception("Telegram reminder failed for habit %s", habit.pk)
            continue
        if sent:
            sent_ids.append(habit.pk)

    if sent_ids:
        Habit.objects.filter(pk__in=sent_ids).update(last_notified_at=now)

    return len(sent_ids)
