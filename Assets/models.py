from django.conf import settings
from django.db import models
from django.db.models import Q

from .fields import SpecsField


class Organization(models.Model):
    name = models.CharField(max_length=60)

    def __str__(self):
        return self.name


class Asset(models.Model):
    class Status(models.TextChoices):
        REQUESTED = "collected", "Awaiting Head of Department"
        HOD_FIRST = "approved_hod_first", "Awaiting Asset Management"
        ASSETS_FIRST = "approved_assets", "Awaiting Head of Department"
        APPROVED = "approved_hod", "Awaiting departure check"
        IN_TRANSIT = "security_source", "In transit"
        ARRIVED = "security_destination", "Completed (legacy)"
        COMPLETED = "delivered", "Completed"

    name = models.CharField(max_length=60)
    asset_type = models.CharField(max_length=60, blank=True)
    brand = models.CharField(max_length=30, blank=True)
    description = models.TextField(max_length=500)
    serial = models.TextField(max_length=100)
    quantity = models.PositiveIntegerField(null=True, blank=True)
    destination = models.ForeignKey(Organization, on_delete=models.PROTECT, related_name="destination")
    source = models.ForeignKey(Organization, on_delete=models.PROTECT, related_name="souce")
    specs = SpecsField(models.CharField(max_length=100), max_length=100, default=list, blank=True)
    date_created = models.DateField(auto_now_add=True)
    requested_at = models.DateTimeField(null=True, blank=True)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    requester_name = models.CharField(max_length=301, blank=True)
    requester_ec = models.CharField(max_length=30, blank=True)
    status = models.CharField(max_length=255, default=Status.REQUESTED, choices=Status.choices)
    rejected = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    tracker_id = models.CharField(max_length=64, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    location_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tracker_id"],
                condition=Q(rejected=False)
                & ~Q(tracker_id="")
                & ~Q(status__in=["security_destination", "delivered"]),
                name="unique_active_relocation_tracker",
            ),
        ]

    def __str__(self):
        return self.name


class RelocationEvent(models.Model):
    class Action(models.TextChoices):
        REQUESTED = "requested", "Request submitted"
        HOD = "hod", "Head of Department approved"
        ASSETS = "assets", "Asset Management approved"
        DEPARTURE = "departure", "Source security verified departure"
        ARRIVAL = "arrival", "Destination security verified arrival"
        DECLINED = "declined", "Request declined"

    asset = models.ForeignKey(Asset, on_delete=models.PROTECT, related_name="events")
    action = models.CharField(max_length=20, choices=Action.choices)
    actor_name = models.CharField(max_length=301)
    actor_ec = models.CharField(max_length=30)
    actor_role = models.CharField(max_length=30)
    campus_name = models.CharField(max_length=60)
    note = models.CharField(max_length=500, blank=True)
    occurred_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["occurred_at", "id"]
        constraints = [
            models.UniqueConstraint(fields=["asset", "action"], name="unique_relocation_event"),
        ]

