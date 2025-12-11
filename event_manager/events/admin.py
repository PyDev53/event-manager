from django.contrib import admin

from event_manager.events.models.event import Event
from event_manager.events.models.user_profile import UserProfile


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("name", "event_type", "start_date", "end_date", "capacity", "created_by")
    search_fields = ("name", "description")
    list_filter = ("event_type", "start_date", "end_date")


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("username", "email", "organization")
    search_fields = ("username", "email")

