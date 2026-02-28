from django.contrib import admin
from .models import WebhookEvent


@admin.register(WebhookEvent)
class WebhookEventAdmin(admin.ModelAdmin):
    """Admin configuration for WebhookEvent model"""
    list_display = ('event_id', 'event_type', 'status', 'attempts', 'created_at', 'updated_at')
    list_filter = ('status', 'created_at', 'event_type')
    search_fields = ('event_id', 'event_type')
    readonly_fields = ('created_at', 'updated_at', 'attempts')
    fieldsets = (
        ('Event Information', {
            'fields': ('event_id', 'event_type', 'payload'),
        }),
        ('Processing Status', {
            'fields': ('status', 'attempts', 'last_error'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )
