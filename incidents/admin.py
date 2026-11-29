from django.contrib import admin
from .models import Incident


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