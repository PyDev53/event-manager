import pytest
from django.urls import reverse
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_user_registration_and_login_flow():
    client = APIClient()
    register_resp = client.post(
        reverse("register"),
        {"username": "alice", "email": "alice@example.com", "password": "strongpass123"},
        format="json",
    )
    assert register_resp.status_code == 201
    tokens = register_resp.data["tokens"]
    assert "access" in tokens and "refresh" in tokens

    login_resp = client.post(
        reverse("login"),
        {"username": "alice", "password": "strongpass123"},
        format="json",
    )
    assert login_resp.status_code == 200
    assert "access" in login_resp.data["tokens"]


@pytest.mark.django_db
def test_token_refresh():
    client = APIClient()
    reg_resp = client.post(
        reverse("register"),
        {"username": "bob", "email": "bob@example.com", "password": "strongpass123"},
        format="json",
    )
    refresh = reg_resp.data["tokens"]["refresh"]
    refresh_resp = client.post(reverse("token-refresh"), {"refresh": refresh}, format="json")
    assert refresh_resp.status_code == 200
    assert "access" in refresh_resp.data

