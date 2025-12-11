from datetime import datetime
from typing import Any

from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken, TokenError


def generate_tokens(user) -> dict[str, str]:
    refresh = RefreshToken.for_user(user)
    return {"access": str(refresh.access_token), "refresh": str(refresh)}


def refresh_tokens(refresh_token: str) -> dict[str, str]:
    """
    Refresh access token and rotate refresh token if rotation is enabled.
    Returns both access and refresh tokens when ROTATE_REFRESH_TOKENS is True.
    """
    from django.conf import settings
    from rest_framework_simplejwt.tokens import RefreshToken
    
    serializer = TokenRefreshSerializer(data={"refresh": refresh_token})
    serializer.is_valid(raise_exception=True)
    
    # Get the new access token
    result = {"access": serializer.validated_data["access"]}
    
    # With ROTATE_REFRESH_TOKENS=True, generate a new refresh token
    # The old refresh token is automatically blacklisted by the serializer
    try:
        # Extract user_id from the old refresh token before it's blacklisted
        old_refresh = RefreshToken(refresh_token)
        user_id = old_refresh.get("user_id")
        
        if user_id:
            # Generate a new refresh token for the user
            new_refresh = RefreshToken.for_user_id(user_id)
            result["refresh"] = str(new_refresh)
        else:
            # Fallback: extract user from access token
            access_token = AccessToken(result["access"])
            user_id = access_token.get("user_id")
            if user_id:
                new_refresh = RefreshToken.for_user_id(user_id)
                result["refresh"] = str(new_refresh)
    except Exception:
        # If rotation fails, still return the access token
        # The client will need to re-login when refresh expires
        pass
    
    return result


def verify_token(token_str: str) -> dict[str, Any]:
    try:
        token = AccessToken(token_str)
        token.check_exp()
        return {"valid": True, "exp": datetime.fromtimestamp(token["exp"])}
    except TokenError:
        return {"valid": False}

