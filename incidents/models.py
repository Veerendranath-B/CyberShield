from django.conf import settings
from django.db import models


class Incident(models.Model):

    SEVERITY_CHOICES = [
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
        ('Critical', 'Critical'),
    ]

    STATUS_CHOICES = [
        ('Open', 'Open'),
        ('In Progress', 'In Progress'),
        ('Resolved', 'Resolved'),
        ('Closed', 'Closed'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()

    severity = models.CharField(
        max_length=10,
        choices=SEVERITY_CHOICES,
        default='Medium'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Open'
    )

    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title



class AuditLog(models.Model):
    class Event(models.TextChoices):
        LOGIN_SUCCESS = "LOGIN_SUCCESS", "Successful login"
        LOGIN_FAILED = "LOGIN_FAILED", "Failed login"
        ACCOUNT_LOCKED = "ACCOUNT_LOCKED", "Account locked"
        LOGOUT = "LOGOUT", "Logout"
        INCIDENT_CREATED = "INCIDENT_CREATED", "Incident created"
        INCIDENT_UPDATED = "INCIDENT_UPDATED", "Incident updated"
        INCIDENT_DELETED = "INCIDENT_DELETED", "Incident deleted"
        ACCESS_DENIED = "ACCESS_DENIED", "Access denied"

    event = models.CharField(
        max_length=32,
        choices=Event.choices,
        db_index=True,
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="security_audit_events",
    )
    username = models.CharField(max_length=150, blank=True)
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
    )
    incident_id = models.PositiveBigIntegerField(
        null=True,
        blank=True,
    )
    details = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
    )

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.event} - {self.username} - {self.created_at}"
