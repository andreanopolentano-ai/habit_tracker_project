"""Tests for registration, JWT, profile, docs, and CORS."""

from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from users.models import User


class UserApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email="owner@example.com",
            password="StrongPass123!",
        )

    def test_registration_hashes_password(self):
        response = self.client.post(
            reverse("users:register"),
            {
                "email": "new@example.com",
                "password": "OtherStrong123!",
                "first_name": "Иван",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="new@example.com")
        self.assertTrue(user.check_password("OtherStrong123!"))

    def test_duplicate_registration_is_rejected(self):
        response = self.client.post(
            reverse("users:register"),
            {
                "email": self.user.email,
                "password": "OtherStrong123!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_jwt_authorization_and_profile_update(self):
        token_response = self.client.post(
            reverse("users:token"),
            {
                "email": self.user.email,
                "password": "StrongPass123!",
            },
            format="json",
        )
        self.assertEqual(token_response.status_code, status.HTTP_200_OK)
        self.assertIn("access", token_response.data)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token_response.data['access']}"
        )
        response = self.client.patch(
            reverse("users:me"),
            {"telegram_chat_id": "123456"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.telegram_chat_id, "123456")

    def test_profile_requires_authentication(self):
        response = self.client.get(reverse("users:me"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_docs_and_cors_are_available(self):
        docs_response = self.client.get(reverse("swagger-ui"))
        self.assertEqual(docs_response.status_code, status.HTTP_200_OK)

        cors_response = self.client.options(
            reverse("users:register"),
            HTTP_ORIGIN="http://localhost:3000",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
        )
        self.assertEqual(
            cors_response.headers.get("access-control-allow-origin"),
            "http://localhost:3000",
        )
