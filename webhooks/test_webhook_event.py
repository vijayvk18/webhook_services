import uuid

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from webhooks.models import WebhookEvent


@pytest.mark.django_db
def test_idempotency_no_duplicates():
    client = APIClient()
    event_id = str(uuid.uuid4())
    payload = {"event_id": event_id, "event_type": "test_event", "payload": {"foo": "bar"}}
    url = reverse("webhooks:webhook-list-create")
    response1 = client.post(url, payload, format="json")
    response2 = client.post(url, payload, format="json")
    assert response1.status_code == 201
    assert response2.status_code == 200
    assert response2.data["message"] == "Duplicate ignored"
    assert WebhookEvent.objects.filter(event_id=event_id).count() == 1


@pytest.mark.django_db
def test_success_processing():
    client = APIClient()
    event_id = str(uuid.uuid4())
    payload = {"event_id": event_id, "event_type": "success_event", "payload": {"foo": "bar"}}
    url = reverse("webhooks:webhook-list-create")
    response = client.post(url, payload, format="json")
    assert response.status_code == 201
    webhook = WebhookEvent.objects.get(event_id=event_id)
    assert webhook.status == "processed"


@pytest.mark.django_db
def test_fail_processing():
    client = APIClient()
    event_id = str(uuid.uuid4())
    payload = {"event_id": event_id, "event_type": "fail_event", "payload": {"foo": "bar"}}
    url = reverse("webhooks:webhook-list-create")
    response = client.post(url, payload, format="json")
    assert response.status_code == 201
    webhook = WebhookEvent.objects.get(event_id=event_id)
    assert webhook.status == "failed"


@pytest.mark.django_db
def test_retry_success_using_force_success():
    client = APIClient()
    event_id = str(uuid.uuid4())
    payload = {"event_id": event_id, "event_type": "fail_event", "payload": {"foo": "bar"}}
    url = reverse("webhooks:webhook-list-create")
    client.post(url, payload, format="json")
    retry_url = reverse("webhooks:webhook-retry", args=[event_id])
    retry_payload = {"payload": {"force_success": True}}
    retry_response = client.post(retry_url, retry_payload, format="json")
    assert retry_response.status_code == 200
    webhook = WebhookEvent.objects.get(event_id=event_id)
    assert webhook.status == "processed"
    webhook = WebhookEvent.objects.get(event_id=event_id)
    assert webhook.status == "processed"
