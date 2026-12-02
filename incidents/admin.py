from django.contrib import admin
from .models import Incident
from .models import AuditLog
from django.db import transaction
from .audit import record_event


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'severity',
        'status',
        'reported_by',
        'created_at',
    )

    list_filter = ('severity', 'status')
    search_fields = ('title', 'description')
    readonly_fields = ('created_at', 'updated_at')

    # Method 1: Audit incident creation and updates
    def save_model(self, request, obj, form, change):
        with transaction.atomic():
            super().save_model(request, obj, form, change)

            event = (
                AuditLog.Event.INCIDENT_UPDATED
                if change
                else AuditLog.Event.INCIDENT_CREATED
            )

            record_event(
                request,
                event,
                incident_id=obj.pk,
                details="Source: Django Admin; changed: "
                + ", ".join(form.changed_data),
            )
            
    # Method 2: Audit incident deletion
    def delete_model(self, request, obj):
        with transaction.atomic():
            record_event(
                request,
                AuditLog.Event.INCIDENT_DELETED,
                incident_id=obj.pk,
                details="Source: Django Admin",
            )
            super().delete_model(request, obj)

    def delete_queryset(self, request, queryset):
        with transaction.atomic():
            for obj in queryset:
                record_event(
                    request,
                    AuditLog.Event.INCIDENT_DELETED,
                    incident_id=obj.pk,
                    details="Source: Django Admin bulk deletion",
                )

            super().delete_queryset(request, queryset)



@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = (
        "created_at",
        "event",
        "username",
        "ip_address",
        "incident_id",
    )

    list_filter = ("event", "created_at")
    search_fields = ("username", "details")
    ordering = ("-created_at",)

    readonly_fields = (
        "created_at",
        "event",
        "actor",
        "username",
        "ip_address",
        "incident_id",
        "details",
    )

    def has_module_permission(self, request):
        return request.user.is_active and request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_active and request.user.is_superuser

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
