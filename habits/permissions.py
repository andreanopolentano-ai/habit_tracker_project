"""Object permissions for habits."""

from rest_framework.permissions import BasePermission


class IsHabitOwner(BasePermission):
    """Allow object changes only to the habit owner."""

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.user_id == request.user.id
