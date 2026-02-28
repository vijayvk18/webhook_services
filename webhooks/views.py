from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import WebhookEvent
from .serializers import WebhookEventSerializer


class WebhookEventView(APIView):
    """
    API View for managing webhook events.
    """

    def post(self, request):
        """
        Receive and process webhook events.

        If event_id already exists → return 200 "Duplicate ignored"
        Else save and process immediately
        """
        if not request.data.get("event_id") or not request.data.get("event_type"):
            return Response(
                {"error": "event_id and event_type are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Check for idempotency - if event_id already exists, return 200 with message
        try:
            webhook_event = WebhookEvent.objects.get(event_id=request.data["event_id"])
            return Response(
                {
                    "message": "Duplicate ignored",
                    "event_id": request.data["event_id"],
                    "status": webhook_event.status,
                },
                status=status.HTTP_200_OK,
            )
        except WebhookEvent.DoesNotExist:
            pass

        serializer = WebhookEventSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        instance = serializer.save()
        process_webhook_event(instance)
        return Response(
            WebhookEventSerializer(instance).data,
            status=status.HTTP_201_CREATED,
        )

    def get(self, request):
        """
        List events with pagination and optional status filter.

        Query parameters:
        - status: Filter by status (received, processed, failed)
        - limit: Number of results per page (default: 10)
        - offset: Page number for pagination
        """
        webhook_event_data = WebhookEvent.objects.all()

        # Filter by status if provided
        status_filter = request.query_params.get("status")
        if status_filter:
            webhook_event_data = webhook_event_data.filter(status=status_filter)

        # Pagination
        limit = int(request.query_params.get("limit", 10))
        offset = int(request.query_params.get("offset", 0))
        if limit < 1 or offset < 0:
            return Response(
                {"error": "limit must be >= 1 and offset must be >= 0"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Get total count
        total_count = webhook_event_data.count()

        # Apply pagination
        events = webhook_event_data[offset : offset + limit]

        serializer = WebhookEventSerializer(events, many=True)
        return Response(
            {
                "total_count": total_count,
                "count": len(serializer.data),
                "limit": limit,
                "offset": offset,
                "results": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


def process_webhook_event(webhook_event, retry=False):
    """
    Process the webhook event.
    - Increment attempts
    - Check if event_type contains 'fail' to determine success/failure
    - Update status accordingly
    """
    webhook_event.attempts += 1
    force_success = bool(retry and webhook_event.payload.get("force_success") is True)

    # Check if this should fail based on event_type
    if "fail" in webhook_event.event_type.lower() and not force_success:
        webhook_event.status = "failed"
        webhook_event.last_error = f"Event type contains 'fail': {webhook_event.event_type}"
    else:
        # Success case - process the event
        webhook_event.status = "processed"
        webhook_event.last_error = ""

    webhook_event.save()
    return True


class WebhookEventRetryView(APIView):
    """
    API View for retrying webhook events.
    """

    def post(self, request, event_id=None):
        """
        Retry processing a webhook event.

        - 404 if not found
        - If already processed → return message
        - If failed → process again
        - Retry must be able to succeed if payload.force_success = true
        """
        try:
            webhook_event = WebhookEvent.objects.get(event_id=event_id)
        except WebhookEvent.DoesNotExist:
            return Response(
                {
                    "detail": f"Webhook event with id '{event_id}' was not found.",
                    "event_id": event_id,
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # If already processed, return message
        if webhook_event.status == "processed":
            return Response(
                {
                    "message": "Event already processed",
                    "event_id": event_id,
                    "status": webhook_event.status,
                },
                status=status.HTTP_200_OK,
            )

        # If failed or received, process again
        if webhook_event.status in ["failed", "received"]:
            payload = request.data.get("payload")
            if payload:
                webhook_event.payload = payload
                webhook_event.save()
            process_webhook_event(webhook_event, retry=True)
            serializer = WebhookEventSerializer(webhook_event)
            return Response(
                {
                    "message": "Event retried successfully",
                    "data": serializer.data,
                },
                status=status.HTTP_200_OK,
            )

        return Response(
            {
                "message": "No retry needed",
                "event_id": event_id,
                "status": webhook_event.status,
            },
            status=status.HTTP_200_OK,
        )
