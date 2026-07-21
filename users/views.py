"""Registration, authentication, and current profile endpoints."""

from drf_spectacular.utils import extend_schema
from rest_framework.generics import CreateAPIView, RetrieveUpdateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from users.serializers import RegisterSerializer, UserSerializer


class RegisterAPIView(CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = (AllowAny,)

    @extend_schema(
        summary="Регистрация пользователя",
        description=(
            "Создаёт пользователя. Telegram chat ID можно указать сразу "
            "или добавить позже через профиль."
        ),
        tags=["Пользователи"],
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class MeAPIView(RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self):
        return self.request.user

    @extend_schema(
        summary="Получить свой профиль",
        tags=["Пользователи"],
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        summary="Обновить свой профиль",
        description="Позволяет сохранить Telegram chat ID для напоминаний.",
        tags=["Пользователи"],
    )
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)

    @extend_schema(
        summary="Полностью обновить свой профиль",
        tags=["Пользователи"],
    )
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)


class DocumentedTokenObtainPairView(TokenObtainPairView):
    @extend_schema(summary="Авторизация и получение JWT", tags=["Авторизация"])
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class DocumentedTokenRefreshView(TokenRefreshView):
    @extend_schema(summary="Обновление access-токена", tags=["Авторизация"])
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)
