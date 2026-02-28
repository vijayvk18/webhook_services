from django.db import models


class WebhookEvent(models.Model):
    STATUS_CHOICES = [
        ("received", "Received"),
        ("processed", "Processed"),
        ("failed", "Failed"),
    ]

    event_id = models.UUIDField(unique=True, help_text="Unique identifier for the webhook event")
    event_type = models.CharField(max_length=255, help_text="Type of webhook event")
    payload = models.JSONField(blank=True, help_text="JSON payload of the webhook event")
    status = models.CharField(
        max_length=50,
        choices=STATUS_CHOICES,
        default="received",
        help_text="Current status of the event processing",
    )
    attempts = models.IntegerField(default=0, help_text="Number of processing attempts")
    last_error = models.TextField(blank=True, default="", help_text="Error message from the last failed attempt")
    created_at = models.DateTimeField(auto_now_add=True, help_text="Timestamp when the event was received")
    updated_at = models.DateTimeField(auto_now=True, help_text="Timestamp of the last update")

    class Meta:
        db_table = "webhook_events"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "-created_at"]),
        ]
