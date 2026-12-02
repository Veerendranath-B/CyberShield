from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from django.contrib import messages
from django.shortcuts import redirect
from .forms import IncidentForm
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.http import Http404
from .audit import record_event

from .models import Incident, AuditLog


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
        record_event(
            request,
            AuditLog.Event.ACCESS_DENIED,
            details="Unauthorised dashboard access",
        )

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
        record_event(
            request,
            AuditLog.Event.ACCESS_DENIED,
            details="Unauthorised incident creation attempt",
        )
        raise PermissionDenied

    if request.method == "POST":
        form = IncidentForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                incident = form.save(commit=False)
                incident.reported_by = user
                incident.save()

                record_event(
                    request,
                    AuditLog.Event.INCIDENT_CREATED,
                    incident_id=incident.pk,
                )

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
        incident = Incident.objects.filter(
            pk=pk,
            reported_by=user,
        ).first()

        if incident is None:
            record_event(
                request,
                AuditLog.Event.ACCESS_DENIED,
                incident_id=pk,
                details="Unavailable incident edit requested",
            )
            raise Http404


    else:
        record_event(
            request,
            AuditLog.Event.ACCESS_DENIED,
            details="Unauthorised incident update attempt",
        )
        raise PermissionDenied

    if request.method == "POST":
        form = IncidentForm(
            request.POST,
            instance=incident
        )

        
        if form.is_valid():
            changed_fields = list(form.changed_data)

            with transaction.atomic():
                form.save()

                if changed_fields:
                    record_event(
                        request,
                        AuditLog.Event.INCIDENT_UPDATED,
                        incident_id=incident.pk,
                        details="Changed fields: " + ", ".join(changed_fields),
                    )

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
        record_event(
            request,
            AuditLog.Event.ACCESS_DENIED,
            incident_id=pk,
            details="Unauthorised incident deletion attempt",
        )
        raise PermissionDenied


    incident = get_object_or_404(Incident, pk=pk)

    
    if request.method == "POST":
        with transaction.atomic():
            record_event(
                request,
                AuditLog.Event.INCIDENT_DELETED,
                incident_id=incident.pk,
            )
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
