"""Tests for Telegram Bot API helpers."""

from unittest.mock import Mock, patch

from django.test import SimpleTestCase, override_settings

from telegram_bot.services import send_telegram_message, telegram_request


class TelegramServiceTests(SimpleTestCase):
    @override_settings(TELEGRAM_BOT_TOKEN="")
    def test_request_without_token_returns_false_result(self):
        result = telegram_request("sendMessage", {"chat_id": "1", "text": "x"})
        self.assertFalse(result["ok"])

    @override_settings(TELEGRAM_BOT_TOKEN="test-token")
    @patch("telegram_bot.services.requests.post")
    def test_send_message_calls_telegram_api(self, mocked_post):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = {"ok": True}
        mocked_post.return_value = response

        sent = send_telegram_message("123", "Напоминание")

        self.assertTrue(sent)
        mocked_post.assert_called_once()
        _, kwargs = mocked_post.call_args
        self.assertEqual(kwargs["json"]["chat_id"], "123")
