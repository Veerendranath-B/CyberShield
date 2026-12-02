
from ipaddress import ip_address

from .models import AuditLog


def record_event(
    request,
    event,
    *,
    user=None,
    username=None,
    incident_id=None,
    details="",
):
    if user is None and request is not None:
        candidate = getattr(request, "user", None)
        if candidate is not None and candidate.is_authenticated:
            user = candidate

    raw_ip = (
        request.META.get("REMOTE_ADDR", "")
        if request is not None
        else ""
    )

    try:
        client_ip = str(ip_address(raw_ip)) if raw_ip else None
    except ValueError:
        client_ip = None

    recorded_username = (
        username
        if username is not None
        else user.get_username() if user else ""
    )

    return AuditLog.objects.create(
        event=event,
        actor=user,
        username=str(recorded_username)[:150],
        ip_address=client_ip,
        incident_id=incident_id,
        details=str(details)[:255],
    )
