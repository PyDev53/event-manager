from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from event_manager.events.serializers.user_serializer import (
    LoginSerializer,
    RegisterSerializer,
    UserSerializer,
)
from event_manager.events.services import auth_service, token_service


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user, tokens = auth_service.register_user(**serializer.validated_data)
        return Response(
            {"user": UserSerializer(user).data, "tokens": tokens},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user, tokens = auth_service.login_user(**serializer.validated_data)
        return Response({"user": UserSerializer(user).data, "tokens": tokens})


class TokenRefreshView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response({"detail": "Refresh token required."}, status=400)
        tokens = token_service.refresh_tokens(refresh_token)
        return Response(tokens)


class TokenVerifyView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        token = request.data.get("token")
        if not token:
            return Response({"detail": "Token required."}, status=400)
        result = token_service.verify_token(token)
        status_code = 200 if result.get("valid") else 401
        return Response(result, status=status_code)

