"""Print recent Telegram chat IDs without exposing the bot token."""

from django.core.management.base import BaseCommand

from telegram_bot.services import get_telegram_updates


class Command(BaseCommand):
    help = "Show chat IDs from recent Telegram bot updates."

    def handle(self, *args, **options):
        updates = get_telegram_updates()
        if not updates:
            self.stdout.write(
                "Обновлений нет. Отправьте боту сообщение /start и повторите команду."
            )
            return

        for update in updates:
            message = update.get("message") or update.get("channel_post") or {}
            chat = message.get("chat") or {}
            chat_id = chat.get("id")
            username = chat.get("username") or "—"
            text = message.get("text") or "—"
            if chat_id is not None:
                self.stdout.write(
                    f"chat_id={chat_id}; username={username}; text={text}"
                )
