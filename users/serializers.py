"""Serializers for registration and profile management."""

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from users.models import User


class RegisterSerializer(serializers.ModelSerializer):
    """Register a user with a securely hashed password."""

    password = serializers.CharField(
        write_only=True,
        min_length=8,
        validators=(validate_password,),
    )

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "password",
            "first_name",
            "last_name",
            "telegram_chat_id",
        )
        read_only_fields = ("id",)

    def create(self, validated_data):
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)


class UserSerializer(serializers.ModelSerializer):
    """Current user profile."""

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "telegram_chat_id",
            "date_joined",
        )
        read_only_fields = ("id", "email", "date_joined")


class PublicUserSerializer(serializers.ModelSerializer):
    """Safe user data included with public habits."""

    class Meta:
        model = User
        fields = ("id", "first_name")
