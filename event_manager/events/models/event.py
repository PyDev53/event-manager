from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Event(models.Model):
    """Represents an event with capacity, type, and attendee tracking."""

    EVENT_TYPES = [
        ("conference", "Conference"),
        ("meetup", "Meetup"),
        ("webinar", "Webinar"),
        ("workshop", "Workshop"),
        ("other", "Other"),
    ]

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    event_type = models.CharField(max_length=50, choices=EVENT_TYPES, default="other")
    capacity = models.PositiveIntegerField(default=50)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="created_events",
        on_delete=models.CASCADE,
    )
    attendees = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="events_attending",
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["start_date"]

    def clean(self):
        if self.end_date <= self.start_date:
            raise ValidationError("End date must be after start date.")

    @property
    def is_past(self) -> bool:
        return self.end_date < timezone.now()

    def __str__(self) -> str:
        return f"{self.name} ({self.start_date.date()})"

