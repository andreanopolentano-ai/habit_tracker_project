"""Minimal Telegram Bot API client."""

from typing import Any

import requests
from django.conf import settings


def telegram_request(method: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Call a Telegram Bot API method and return decoded JSON."""

    if not settings.TELEGRAM_BOT_TOKEN:
        return {"ok": False, "description": "TELEGRAM_BOT_TOKEN is not set"}

    response = requests.post(
        f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/{method}",
        json=payload,
        timeout=15,
    )
    response.raise_for_status()
    return response.json()


def send_telegram_message(chat_id: str, text: str) -> bool:
    """Send one Telegram message."""

    result = telegram_request(
        "sendMessage",
        {
            "chat_id": chat_id,
            "text": text,
        },
    )
    return bool(result.get("ok"))


def get_telegram_updates() -> list[dict[str, Any]]:
    """Return recent updates so a user can identify a chat ID."""

    result = telegram_request("getUpdates", {})
    if not result.get("ok"):
        return []
    return result.get("result", [])


def build_habit_message(habit) -> str:
    """Build a clear reminder from a habit instance."""

    lines = [
        "Напоминание о привычке",
        f"Действие: {habit.action}",
        f"Время: {habit.time:%H:%M}",
        f"Место: {habit.place}",
        f"Выполнить за: {habit.duration} сек.",
    ]
    if habit.related_habit:
        lines.append(f"После этого: {habit.related_habit.action}")
    elif habit.reward:
        lines.append(f"Вознаграждение: {habit.reward}")
    return "\n".join(lines)
