from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from .models import Incident


@login_required
def dashboard(request):
    user = request.user

    is_admin = (
        user.is_superuser
        or user.groups.filter(name="Admin").exists()
    )

    is_analyst = user.groups.filter(
        name="Analyst"
    ).exists()

    if is_admin:
        incidents = Incident.objects.all()
        role = "Administrator"

    elif is_analyst:
        incidents = Incident.objects.filter(
            reported_by=user
        )
        role = "Analyst"

    else:
        raise PermissionDenied(
            "You do not have access to this dashboard."
        )

    incidents = incidents.select_related(
        "reported_by"
    ).order_by("-created_at")

    return render(
        request,
        "incidents/dashboard.html",
        {
            "incidents": incidents,
            "role": role,
        },
    )