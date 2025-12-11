from django.urls import include, path
from rest_framework.routers import DefaultRouter

from event_manager.events.views.auth_views import LoginView, RegisterView, TokenRefreshView, TokenVerifyView
from event_manager.events.views.event_views import EventViewSet

router = DefaultRouter()
router.register("events", EventViewSet, basename="event")

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("auth/token/verify/", TokenVerifyView.as_view(), name="token-verify"),
    path("", include(router.urls)),
]

