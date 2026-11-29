
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),

    path(
        "incidents/new/",
        views.incident_create,
        name="incident_create",
    ),

    path(
        "incidents/<int:pk>/edit/",
        views.incident_update,
        name="incident_update",
    ),


    path(
        "incidents/<int:pk>/delete/",
        views.incident_delete,
        name="incident_delete",
    ),

]
