from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError

from event_manager.events.repositories import user_repository
from event_manager.events.services import token_service


def register_user(username: str, email: str, password: str):
    existing = user_repository.get_by_username(username)
    if existing:
        raise ValidationError("Username already exists.")
    user = user_repository.create_user(username=username, email=email, password=password)
    tokens = token_service.generate_tokens(user)
    return user, tokens


def login_user(username: str, password: str):
    user = authenticate(username=username, password=password)
    if not user:
        raise ValidationError("Invalid credentials.")
    tokens = token_service.generate_tokens(user)
    return user, tokens

