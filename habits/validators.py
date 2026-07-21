"""Reusable business-rule validators for habits."""

from django.core.exceptions import ValidationError


def validate_habit_constraints(
    *,
    is_pleasant: bool,
    related_habit,
    reward: str,
    user=None,
    habit_id: int | None = None,
) -> None:
    """Validate cross-field rules from the coursework specification."""

    errors: dict[str, str] = {}
    normalized_reward = (reward or "").strip()

    if related_habit and normalized_reward:
        errors["reward"] = (
            "Нельзя одновременно указывать вознаграждение и связанную привычку."
        )

    if is_pleasant and (related_habit or normalized_reward):
        errors["is_pleasant"] = (
            "У приятной привычки не может быть вознаграждения или связанной привычки."
        )

    if related_habit and not related_habit.is_pleasant:
        errors["related_habit"] = (
            "Связанной может быть только привычка с признаком приятной."
        )

    if related_habit and habit_id and related_habit.pk == habit_id:
        errors["related_habit"] = "Привычку нельзя связать саму с собой."

    if related_habit and user and related_habit.user_id != user.pk:
        errors["related_habit"] = (
            "Можно выбирать только собственную приятную привычку."
        )

    if errors:
        raise ValidationError(errors)
