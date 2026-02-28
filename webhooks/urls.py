from django.urls import path

from .views import WebhookEventRetryView, WebhookEventView

app_name = "webhooks"

urlpatterns = [
    path("webhooks/", WebhookEventView.as_view(), name="webhook-list-create"),
    path("webhooks/<str:event_id>/retry", WebhookEventRetryView.as_view(), name="webhook-retry"),
]
