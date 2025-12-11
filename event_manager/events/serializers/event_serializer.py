from django.utils import timezone
from rest_framework import serializers

from event_manager.events.models.event import Event
from event_manager.events.serializers.user_serializer import UserSerializer


class EventSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    attendees = UserSerializer(read_only=True, many=True)
    attendee_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id",
            "name",
            "description",
            "start_date",
            "end_date",
            "event_type",
            "capacity",
            "created_by",
            "attendees",
            "attendee_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_by", "created_at", "updated_at"]

    def get_attendee_count(self, obj: Event) -> int:
        return obj.attendees.count()

    def validate(self, data):
        start = data.get("start_date", getattr(self.instance, "start_date", None))
        end = data.get("end_date", getattr(self.instance, "end_date", None))
        if start and end and end <= start:
            raise serializers.ValidationError("End date must be after start date.")
        capacity = data.get("capacity", getattr(self.instance, "capacity", None))
        if capacity is not None and capacity < 1:
            raise serializers.ValidationError("Capacity must be at least 1.")
        return data

