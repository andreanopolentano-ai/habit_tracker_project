from django.urls import path

from users.views import (
    DocumentedTokenObtainPairView,
    DocumentedTokenRefreshView,
    MeAPIView,
    RegisterAPIView,
)

app_name = "users"

urlpatterns = [
    path("register/", RegisterAPIView.as_view(), name="register"),
    path("me/", MeAPIView.as_view(), name="me"),
    path("token/", DocumentedTokenObtainPairView.as_view(), name="token"),
    path(
        "token/refresh/",
        DocumentedTokenRefreshView.as_view(),
        name="token-refresh",
    ),
]
