from django.core.exceptions import ValidationError
from django.utils.dateparse import parse_datetime
from django.contrib.auth import get_user_model
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from event_manager.events.models.event import Event
from event_manager.events.serializers.event_serializer import EventSerializer
from event_manager.events.services import event_service


class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj: Event):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.created_by == request.user


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    filterset_fields = ["event_type"]
    search_fields = ["name", "description", "event_type"]
    ordering_fields = ["start_date", "end_date", "name"]

    def get_queryset(self):
        params = {
            "status": self.request.query_params.get("status"),
            "start_after": parse_datetime(self.request.query_params.get("start_after"))
            if self.request.query_params.get("start_after")
            else None,
            "end_before": parse_datetime(self.request.query_params.get("end_before"))
            if self.request.query_params.get("end_before")
            else None,
            "event_type": self.request.query_params.get("event_type"),
            "host": self.request.query_params.get("host"),                  # NEW
            "start_date": self.request.query_params.get("start_date"),      # NEW
        }
        return event_service.filter_events(params)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=["get"], url_path="mine")
    def my_events(self, request):
        events = request.user.created_events.all()
        page = self.paginate_queryset(events)
        serializer = self.get_serializer(page or events, many=True)
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], url_path="register", permission_classes=[permissions.IsAuthenticated])
    def register(self, request, pk=None):
        event = self.get_object()
        try:
            event_service.register_for_event(event, request.user)
            # Refresh event from database to get updated attendee count
            event.refresh_from_db()
            return Response(self.get_serializer(event).data, status=status.HTTP_200_OK)
        except ValidationError as e:
            # Extract message from ValidationError (handles both string and list messages)
            # if hasattr(e, "message") and e.message:
            #     error_message = e.message
            # elif hasattr(e, "messages") and e.messages:
            #     error_message = e.messages[0] if isinstance(e.messages, list) else str(e.messages)
            # else:
            #     error_message = str(e)
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
            
            # Clean up if it's still in list format
            if isinstance(error_message, list) and len(error_message) > 0:
                error_message = error_message[0]
            
            # Remove brackets if present (e.g., "['message']" -> "message")
            error_str = str(error_message).strip()
            if error_str.startswith("['") and error_str.endswith("']"):
                error_str = error_str[2:-2]
            elif error_str.startswith('["') and error_str.endswith('"]'):
                error_str = error_str[2:-2]
            
            return Response({"detail": error_str}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"], url_path="unregister", permission_classes=[permissions.IsAuthenticated])
    def unregister(self, request, pk=None):
        event = self.get_object()
        try:
            event_service.unregister_from_event(event, request.user)
            return Response(self.get_serializer(event).data, status=status.HTTP_200_OK)
        except ValidationError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=["get"], url_path="hosts")
    def list_hosts(self, request):
        User = get_user_model()
        hosts = (
            User.objects
            .filter(created_events__isnull=False)
            .distinct()
            .values_list("username", flat=True)
        )
        return Response(list(hosts))
