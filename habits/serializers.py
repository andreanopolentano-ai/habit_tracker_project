"""Habit serializers and validation."""

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from habits.models import Habit
from habits.validators import validate_habit_constraints
from users.serializers import PublicUserSerializer


class HabitSerializer(serializers.ModelSerializer):
    """Create, update, and display habits."""

    user = PublicUserSerializer(read_only=True)
    related_habit = serializers.PrimaryKeyRelatedField(
        queryset=Habit.objects.none(),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Habit
        fields = (
            "id",
            "user",
            "place",
            "time",
            "action",
            "is_pleasant",
            "related_habit",
            "periodicity",
            "reward",
            "duration",
            "is_public",
            "last_notified_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "user",
            "last_notified_at",
            "created_at",
            "updated_at",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            self.fields["related_habit"].queryset = Habit.objects.filter(
                user=request.user,
                is_pleasant=True,
            )

    def validate(self, attrs):
        instance = self.instance
        request = self.context.get("request")
        user = request.user if request and request.user.is_authenticated else None
        if instance:
            user = instance.user

        is_pleasant = attrs.get(
            "is_pleasant",
            instance.is_pleasant if instance else False,
        )
        related_habit = attrs.get(
            "related_habit",
            instance.related_habit if instance else None,
        )
        reward = attrs.get(
            "reward",
            instance.reward if instance else "",
        )

        try:
            validate_habit_constraints(
                is_pleasant=is_pleasant,
                related_habit=related_habit,
                reward=reward,
                user=user,
                habit_id=instance.pk if instance else None,
            )
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.message_dict) from error

        return attrs
