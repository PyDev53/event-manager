from typing import Optional

from django.db.models import QuerySet

from event_manager.events.models.event import Event
from event_manager.events.models.user_profile import UserProfile


def list_all(filters: dict | None = None) -> QuerySet[Event]:
    qs = Event.objects.all()
    if filters:
        qs = qs.filter(**filters)
    return qs


def list_by_creator(user: UserProfile) -> QuerySet[Event]:
    return Event.objects.filter(created_by=user)


def get_by_id(event_id: int) -> Optional[Event]:
    try:
        return Event.objects.get(id=event_id)
    except Event.DoesNotExist:
        return None


def save(event: Event) -> Event:
    event.full_clean()
    event.save()
    return event

