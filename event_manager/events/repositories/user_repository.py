from typing import Optional

from event_manager.events.models.user_profile import UserProfile


def create_user(username: str, email: str, password: str) -> UserProfile:
    user = UserProfile(username=username, email=email)
    user.set_password(password)
    user.save()
    return user


def get_by_username(username: str) -> Optional[UserProfile]:
    try:
        return UserProfile.objects.get(username=username)
    except UserProfile.DoesNotExist:
        return None

