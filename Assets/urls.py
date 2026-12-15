from django.urls import path

from . import views

urlpatterns = [
    path("organization", views.organizations),
    path("removal", views.removals),
    path("removal/<int:asset_id>/action", views.transition),
    path("report", views.report),
    path("location", views.location),
]
