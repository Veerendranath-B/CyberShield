from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from django.contrib import messages
from django.shortcuts import redirect
from .forms import IncidentForm
from django.shortcuts import get_object_or_404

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
            "can_delete": is_admin,
        },
    )

@login_required
def incident_create(request):
    user = request.user

    allowed = (
        user.is_superuser
        or user.groups.filter(
            name__in=["Admin", "Analyst"]
        ).exists()
    )

    if not allowed:
        raise PermissionDenied

    if request.method == "POST":
        form = IncidentForm(request.POST)

        if form.is_valid():
            incident = form.save(commit=False)
            incident.reported_by = user
            incident.save()

            messages.success(
                request,
                "Incident created successfully."
            )

            return redirect("dashboard")
    else:
        form = IncidentForm()

    return render(
        request,
        "incidents/incident_form.html",
        {"form": form}
    )


@login_required
def incident_update(request, pk):
    user = request.user

    is_admin = (
        user.is_superuser
        or user.groups.filter(name="Admin").exists()
    )

    is_analyst = user.groups.filter(
        name="Analyst"
    ).exists()

    if is_admin:
        incident = get_object_or_404(Incident, pk=pk)

    elif is_analyst:
        incident = get_object_or_404(
            Incident,
            pk=pk,
            reported_by=user
        )

    else:
        raise PermissionDenied

    if request.method == "POST":
        form = IncidentForm(
            request.POST,
            instance=incident
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Incident updated successfully."
            )

            return redirect("dashboard")
    else:
        form = IncidentForm(instance=incident)

    return render(
        request,
        "incidents/incident_form.html",
        {
            "form": form,
            "heading": "Edit Security Incident",
            "button_label": "Update Incident",
        }
    )


@login_required
def incident_delete(request, pk):
    user = request.user

    is_admin = (
        user.is_superuser
        or user.groups.filter(name="Admin").exists()
    )

    if not is_admin:
        raise PermissionDenied

    incident = get_object_or_404(Incident, pk=pk)

    if request.method == "POST":
        incident.delete()

        messages.success(
            request,
            "Incident deleted successfully."
        )

        return redirect("dashboard")

    return render(
        request,
        "incidents/incident_confirm_delete.html",
        {"incident": incident}
    )
