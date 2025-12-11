from django.contrib.auth.models import AbstractUser
from django.db import models


class UserProfile(AbstractUser):
    """Custom user for event manager."""

    organization = models.CharField(max_length=255, blank=True)

    def __str__(self) -> str:
        return self.username

