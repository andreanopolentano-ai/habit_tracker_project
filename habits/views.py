"""CRUD and public habit endpoints."""

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from habits.models import Habit
from habits.pagination import HabitLimitOffsetPagination
from habits.permissions import IsHabitOwner
from habits.serializers import HabitSerializer


@extend_schema_view(
    list=extend_schema(
        summary="Список привычек текущего пользователя",
        tags=["Привычки"],
    ),
    create=extend_schema(
        summary="Создать привычку",
        tags=["Привычки"],
    ),
    retrieve=extend_schema(
        summary="Получить свою привычку",
        tags=["Привычки"],
    ),
    update=extend_schema(
        summary="Полностью изменить свою привычку",
        tags=["Привычки"],
    ),
    partial_update=extend_schema(
        summary="Частично изменить свою привычку",
        tags=["Привычки"],
    ),
    destroy=extend_schema(
        summary="Удалить свою привычку",
        tags=["Привычки"],
    ),
)
class HabitViewSet(ModelViewSet):
    """CRUD only for habits owned by the current user."""

    queryset = Habit.objects.none()
    serializer_class = HabitSerializer
    permission_classes = (IsAuthenticated, IsHabitOwner)
    pagination_class = HabitLimitOffsetPagination

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Habit.objects.none()
        return Habit.objects.filter(user=self.request.user).select_related(
            "user",
            "related_habit",
        )

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @extend_schema(
        summary="Список публичных привычек",
        description=(
            "Возвращает только публичные привычки. Изменять и удалять чужие "
            "привычки через этот эндпоинт нельзя."
        ),
        tags=["Привычки"],
        responses={200: HabitSerializer(many=True)},
    )
    @action(
        detail=False,
        methods=("get",),
        url_path="public",
        permission_classes=(IsAuthenticated,),
    )
    def public(self, request):
        queryset = Habit.objects.filter(is_public=True).select_related(
            "user",
            "related_habit",
        )
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)
