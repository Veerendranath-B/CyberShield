
from django.contrib.auth.signals import (
    user_logged_in,
    user_logged_out,
    user_login_failed,
)
from django.dispatch import receiver
from axes.signals import user_locked_out

from .audit import record_event
from .models import AuditLog


@receiver(user_logged_in, dispatch_uid="cybershield_login_success")
def audit_successful_login(sender, request, user, **kwargs):
    record_event(
        request,
        AuditLog.Event.LOGIN_SUCCESS,
        user=user,
    )


@receiver(user_login_failed, dispatch_uid="cybershield_login_failed")
def audit_failed_login(sender, credentials, request=None, **kwargs):
    record_event(
        request,
        AuditLog.Event.LOGIN_FAILED,
        username=credentials.get("username", ""),
    )


@receiver(user_locked_out, dispatch_uid="cybershield_account_locked")
def audit_account_lockout(
    sender, request, username, ip_address, **kwargs
):
    record_event(
        request,
        AuditLog.Event.ACCOUNT_LOCKED,
        username=username,
    )


@receiver(user_logged_out, dispatch_uid="cybershield_logout")
def audit_logout(sender, request, user, **kwargs):
    if user is not None:
        record_event(
            request,
            AuditLog.Event.LOGOUT,
            user=user,
        )
