from datetime import datetime, timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.utils import timezone

from event_manager.events.models.event import Event
from event_manager.events.models.user_profile import UserProfile
from event_manager.events.repositories import event_repository


def create_event(
    *, user: UserProfile, name: str, description: str, start_date: datetime, end_date: datetime, capacity: int
) -> Event:
    event = Event(
        name=name,
        description=description,
        start_date=start_date,
        end_date=end_date,
        capacity=capacity,
        created_by=user,
    )
    return event_repository.save(event)


def update_event(event: Event, user: UserProfile, **kwargs) -> Event:
    if event.created_by != user:
        raise PermissionDenied("You can only edit events you created.")

    for attr, value in kwargs.items():
        setattr(event, attr, value)
    return event_repository.save(event)


# def register_for_event(event: Event, user: UserProfile) -> Event:
#     now = timezone.now()
    
#     # Check if event has ended (past event) - highest priority
#     if event.end_date < now:
#         raise ValidationError("Already Ended")
    
#     # Check if user is already registered (return early if already registered)
#     if event.attendees.filter(id=user.id).exists():
#         return event
    
#     # Check if event is at capacity - must check before adding user
#     # Get fresh count from database
#     attendee_count = event.attendees.count()
#     if attendee_count >= event.capacity:
#         raise ValidationError("Already Filled")
    
#     # Check if event has started (but not ended) - allow this check but show alert only
#     if event.start_date < now:
#         raise ValidationError("Already Started")
    
#     # All checks passed, add user to event
#     event.attendees.add(user)
#     return event

def register_for_event(event: Event, user: UserProfile) -> Event:
    now = timezone.now()

    # 1. Event already finished (past)
    if event.end_date < now:
        raise ValidationError("Already Finished")

    # 2. User already registered → do nothing or raise error?
    if event.attendees.filter(id=user.id).exists():
        raise ValidationError("Already Registered")

    # 3. Event full (capacity)
    if event.attendees.count() >= event.capacity:
        raise ValidationError("Already Filled")

    # 4. Event already started (but not finished) → optional alert
    if event.start_date < now:
        raise ValidationError("Already Started")

    # 5. Passed all checks → add user
    event.attendees.add(user)
    return event



def unregister_from_event(event: Event, user: UserProfile) -> Event:
    if event.is_past:
        raise ValidationError("Cannot unregister from past events.")
    event.attendees.remove(user)
    return event


def filter_events(params: dict):
    filters = {}
    now = timezone.now()
    status = params.get("status")
    start = params.get("start_after")
    end = params.get("end_before")
    event_type = params.get("event_type")
    # NEW filters
    start_date = params.get("start_date")
    host = params.get("host")

    if start:
        filters["start_date__gte"] = start
    if end:
        filters["end_date__lte"] = end
    if event_type:
        filters["event_type"] = event_type

    # NEW — filter by host username or ID
    if host:
        filters["created_by__username"] = host

    # NEW — filter by event start date
    if start_date:
        # Convert "YYYY-MM-DD" into full-day range
        day_start = datetime.fromisoformat(start_date)
        day_end = day_start + timedelta(days=1)
        filters["start_date__gte"] = day_start
        filters["start_date__lt"] = day_end

    queryset = event_repository.list_all(filters)
    if status == "future":
        queryset = queryset.filter(end_date__gte=now)
    elif status == "past":
        queryset = queryset.filter(end_date__lt=now)
    return queryset

