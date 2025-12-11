from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils.dateparse import parse_datetime
from django.utils import timezone
from rest_framework.test import APIClient

from event_manager.events.models.event import Event
from event_manager.events.models.user_profile import UserProfile


def auth_client(username: str) -> tuple[APIClient, UserProfile]:
    client = APIClient()
    resp = client.post(
        reverse("register"),
        {"username": username, "email": f"{username}@example.com", "password": "strongpass123"},
        format="json",
    )
    token = resp.data["tokens"]["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    user = UserProfile.objects.get(username=username)
    return client, user


@pytest.mark.django_db
def test_create_and_list_events():
    client, _ = auth_client("creator")
    start = timezone.now() + timedelta(days=1)
    end = start + timedelta(hours=2)
    create_resp = client.post(
        reverse("event-list"),
        {
            "name": "My Event",
            "description": "test",
            "start_date": start,
            "end_date": end,
            "capacity": 2,
            "event_type": "workshop",
        },
        format="json",
    )
    assert create_resp.status_code == 201

    list_resp = client.get(reverse("event-list"))
    assert list_resp.status_code == 200
    assert len(list_resp.data) >= 1


@pytest.mark.django_db
def test_capacity_and_registration_rules():
    creator_client, creator = auth_client("creator2")
    attendee_client, attendee = auth_client("attendee1")

    start = timezone.now() + timedelta(days=1)
    end = start + timedelta(hours=1)
    create_resp = creator_client.post(
        reverse("event-list"),
        {
            "name": "Limited",
            "description": "cap test",
            "start_date": start,
            "end_date": end,
            "capacity": 1,
            "event_type": "conference",
        },
        format="json",
    )
    event_id = create_resp.data["id"]

    reg_resp = attendee_client.post(reverse("event-register", args=[event_id]))
    assert reg_resp.status_code == 200

    # second attendee should be blocked
    attendee2_client, _ = auth_client("attendee2")
    reg_resp2 = attendee2_client.post(reverse("event-register", args=[event_id]))
    assert reg_resp2.status_code == 400


@pytest.mark.django_db
def test_owner_can_edit_only_their_event():
    owner_client, _ = auth_client("owner")
    other_client, _ = auth_client("intruder")
    start = timezone.now() + timedelta(days=1)
    end = start + timedelta(hours=1)
    create_resp = owner_client.post(
        reverse("event-list"),
        {
            "name": "Editable",
            "description": "edit me",
            "start_date": start,
            "end_date": end,
            "capacity": 5,
            "event_type": "webinar",
        },
        format="json",
    )
    event_id = create_resp.data["id"]
    bad_resp = other_client.patch(
        reverse("event-detail", args=[event_id]), {"name": "hacked"}, format="json"
    )
    assert bad_resp.status_code == 403

    ok_resp = owner_client.patch(
        reverse("event-detail", args=[event_id]), {"name": "Updated"}, format="json"
    )
    assert ok_resp.status_code == 200
    assert ok_resp.data["name"] == "Updated"


@pytest.mark.django_db
def test_filtering_by_status_and_type():
    client, _ = auth_client("filterer")
    now = timezone.now()

    future_start = now + timedelta(days=2)
    future_end = future_start + timedelta(hours=1)
    past_start = now - timedelta(days=2)
    past_end = past_start + timedelta(hours=1)

    client.post(
        reverse("event-list"),
        {
            "name": "Future Workshop",
            "description": "future",
            "start_date": future_start,
            "end_date": future_end,
            "capacity": 10,
            "event_type": "workshop",
        },
        format="json",
    )
    client.post(
        reverse("event-list"),
        {
            "name": "Past Conference",
            "description": "past",
            "start_date": past_start,
            "end_date": past_end,
            "capacity": 5,
            "event_type": "conference",
        },
        format="json",
    )

    future_resp = client.get(reverse("event-list"), {"status": "future"})
    assert future_resp.status_code == 200
    assert all(
        e["event_type"] in {"workshop", "conference", "webinar", "meetup", "other"}
        for e in future_resp.data
    )
    assert any(e["name"] == "Future Workshop" for e in future_resp.data)
    assert all(
        parse_datetime(e["end_date"]) >= parse_datetime(e["start_date"]) for e in future_resp.data
    )

    type_resp = client.get(reverse("event-list"), {"event_type": "conference"})
    assert type_resp.status_code == 200
    assert all(e["event_type"] == "conference" for e in type_resp.data)


@pytest.mark.django_db
def test_cannot_register_for_past_event():
    creator_client, _ = auth_client("creator3")
    attendee_client, _ = auth_client("latecomer")

    start = timezone.now() - timedelta(days=2)
    end = start + timedelta(hours=1)
    create_resp = creator_client.post(
        reverse("event-list"),
        {
            "name": "Old Event",
            "description": "already finished",
            "start_date": start,
            "end_date": end,
            "capacity": 5,
            "event_type": "meetup",
        },
        format="json",
    )
    event_id = create_resp.data["id"]

    reg_resp = attendee_client.post(reverse("event-register", args=[event_id]))
    assert reg_resp.status_code == 400

