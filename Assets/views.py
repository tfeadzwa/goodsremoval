import csv
from decimal import Decimal
from hmac import compare_digest

from django import forms
from django.conf import settings
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from django.utils.crypto import constant_time_compare
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST, require_http_methods

from Authentication.models import Employee
from Authentication.views import get_employee
from Configurations.api import error, form_error, json_body, limit
from .models import Asset, Organization, RelocationEvent

Status = Asset.Status
Action = RelocationEvent.Action
Role = Employee.Role
COMPLETED = (Status.ARRIVED, Status.COMPLETED)
REPORT_ROLES = (Role.ICT, Role.ASSETS)
TRANSITIONS = {
    (Status.REQUESTED, Role.HOD): (Action.HOD, Status.HOD_FIRST),
    (Status.HOD_FIRST, Role.ASSETS): (Action.ASSETS, Status.APPROVED),
    (Status.ASSETS_FIRST, Role.HOD): (Action.HOD, Status.APPROVED),
    (Status.APPROVED, Role.SECURITY): (Action.DEPARTURE, Status.IN_TRANSIT),
    (Status.IN_TRANSIT, Role.SECURITY): (Action.ARRIVAL, Status.COMPLETED),
}
ACTION_LABELS = {
    Action.HOD: "Approve as Head of Department",
    Action.ASSETS: "Approve for Asset Management",
    Action.DEPARTURE: "Verify departure",
    Action.ARRIVAL: "Verify arrival",
}


class RequestForm(forms.Form):
    name = forms.CharField(max_length=60)
    asset_type = forms.CharField(max_length=60)
    brand = forms.CharField(max_length=30, required=False)
    serial = forms.CharField(max_length=100)
    quantity = forms.IntegerField(min_value=1, max_value=100000)
    destination = forms.ModelChoiceField(queryset=Organization.objects.all())
    description = forms.CharField(max_length=500)
    tracker_id = forms.RegexField(r"\A[A-Za-z0-9_:-]+\Z", max_length=64, required=False)

    def __init__(self, data, staff):
        super().__init__(data)
        self.fields["destination"].queryset = Organization.objects.exclude(pk=staff.organization_id)

    def clean_tracker_id(self):
        return self.cleaned_data["tracker_id"].lower()


class ConfirmationForm(forms.Form):
    action = forms.ChoiceField(choices=[
        (key, label) for key, label in Action.choices if key != Action.REQUESTED
    ])
    ec = forms.CharField(max_length=30)
    password = forms.CharField(max_length=4096, strip=False)
    note = forms.CharField(max_length=500, required=False)
    inspected = forms.BooleanField(required=False)

    def clean(self):
        data = super().clean()
        if data.get("action") == Action.DECLINED and not data.get("note"):
            self.add_error("note", "Enter a reason for declining this request.")
        if data.get("action") in (Action.DEPARTURE, Action.ARRIVAL) and not data.get("inspected"):
            self.add_error("inspected", "Confirm that you matched the equipment to the request.")
        return data


class LocationForm(forms.Form):
    tracker_id = forms.RegexField(r"\A[A-Za-z0-9_:-]+\Z", max_length=64)
    latitude = forms.DecimalField(max_digits=9, decimal_places=6, min_value=Decimal(-90), max_value=Decimal(90))
    longitude = forms.DecimalField(max_digits=9, decimal_places=6, min_value=Decimal(-180), max_value=Decimal(180))
    recorded_at = forms.DateTimeField()


class ReportForm(forms.Form):
    search = forms.CharField(max_length=100, required=False)
    start = forms.DateField(required=False)
    end = forms.DateField(required=False)

    def clean(self):
        data = super().clean()
        if data.get("start") and data.get("end") and data["start"] > data["end"]:
            self.add_error("end", "The end date must be on or after the start date.")
        return data


def visible_assets(staff):
    assets = Asset.objects.all()
    if staff.job_post == Role.SECURITY:
        assets = assets.filter(
            Q(source=staff.organization_id) | Q(destination=staff.organization_id),
            rejected=False,
            status__in=[Status.APPROVED, Status.IN_TRANSIT, *COMPLETED],
        )
    return assets


def next_action(asset, staff):
    if asset.rejected:
        return None
    transition = TRANSITIONS.get((asset.status, staff.job_post))
    if not transition:
        return None
    action, _ = transition
    if action == Action.DEPARTURE and asset.source_id != staff.organization_id:
        return None
    if action == Action.ARRIVAL and asset.destination_id != staff.organization_id:
        return None
    return action


def actor_name(staff):
    return staff.user.get_full_name() or staff.user.get_username()


def record_event(asset, staff, action, note=""):
    RelocationEvent.objects.create(
        asset=asset, action=action, actor_name=actor_name(staff),
        actor_ec=staff.ec, actor_role=staff.job_post,
        campus_name=staff.organization.name, note=note,
    )


def serialize(asset, staff):
    action = next_action(asset, staff)
    status_label = asset.get_status_display()
    current_location = asset.source.name
    if asset.rejected:
        status_label = "Declined"
    elif asset.status in COMPLETED:
        status_label = "Completed"
        current_location = asset.destination.name
    elif asset.status == Status.IN_TRANSIT:
        current_location = "Between campuses"
    return {
        "id": asset.id,
        "reference": f"GR-{asset.id:05d}",
        "name": asset.name,
        "asset_type": asset.asset_type,
        "brand": asset.brand,
        "serial": asset.serial,
        "quantity": asset.quantity,
        "description": asset.description,
        "specs": asset.specs,
        "source": asset.source.name,
        "destination": asset.destination.name,
        "status": "declined" if asset.rejected else "delivered" if asset.status in COMPLETED else asset.status,
        "status_label": status_label,
        "requester": asset.requester_name,
        "requester_ec": asset.requester_ec,
        "requested_at": asset.requested_at or asset.date_created,
        "completed_at": asset.completed_at,
        "current_location": current_location,
        "tracker_id": asset.tracker_id,
        "location": {
            "latitude": asset.latitude,
            "longitude": asset.longitude,
            "recorded_at": asset.location_at,
        } if asset.location_at else None,
        "events": [{
            "action": entry.action, "label": entry.get_action_display(), "name": entry.actor_name,
            "ec": entry.actor_ec, "role": entry.actor_role, "campus": entry.campus_name,
            "note": entry.note, "time": entry.occurred_at,
        } for entry in asset.events.all()],
        "action": action,
        "action_label": ACTION_LABELS.get(action),
        "can_decline": action in (Action.HOD, Action.ASSETS),
    }


@never_cache
@require_GET
def organizations(request):
    if not get_employee(request):
        return error("Sign in to view campuses.", 401)
    return JsonResponse(list(Organization.objects.order_by("name").values("id", "name")), safe=False)


@never_cache
@require_http_methods(["GET", "POST"])
def removals(request):
    staff = get_employee(request)
    if not staff:
        return error("Sign in to view relocation requests.", 401)
    if request.method == "GET":
        assets = visible_assets(staff).select_related("source", "destination").prefetch_related("events")
        return JsonResponse([serialize(asset, staff) for asset in assets.order_by("-date_created", "-id")], safe=False)
    if staff.job_post != Role.ICT:
        return error("Only ICT staff can submit a relocation.", 403)
    if not staff.ec:
        return error("Ask an administrator to add your EC number before submitting a relocation.", 403)
    form = RequestForm(json_body(request), staff)
    if not form.is_valid():
        return form_error(form)
    try:
        with transaction.atomic():
            asset = Asset.objects.create(
                **form.cleaned_data, source=staff.organization, requested_at=timezone.now(),
                requested_by=staff.user, requester_name=actor_name(staff), requester_ec=staff.ec,
            )
            record_event(asset, staff, Action.REQUESTED)
    except IntegrityError:
        tracker = form.cleaned_data["tracker_id"]
        if tracker and Asset.objects.filter(tracker_id=tracker, rejected=False).exclude(status__in=COMPLETED).exists():
            return error("This tracker is already assigned to an active relocation.", 409)
        raise
    return JsonResponse(serialize(asset, staff), status=201)


@never_cache
@require_POST
def transition(request, asset_id):
    staff = get_employee(request)
    if not staff:
        return error("Sign in to confirm this action.", 401)
    if staff.job_post not in (Role.HOD, Role.ASSETS, Role.SECURITY):
        return error("Your role cannot perform this action.", 403)
    form = ConfirmationForm(json_body(request))
    if not form.is_valid():
        return form_error(form)
    data = form.cleaned_data
    if limit(request, "confirmation", str(staff.user_id), 12, record=False):
        return error("Too many confirmation attempts. Try again in a few minutes.", 429)
    ec_matches = constant_time_compare(data["ec"].casefold(), staff.ec.strip().casefold())
    password_matches = staff.user.check_password(data["password"])
    if not staff.ec or not ec_matches or not password_matches:
        limit(request, "confirmation", str(staff.user_id), 12)
        return error("The EC number or password did not match your account.", 403)
    with transaction.atomic():
        asset = visible_assets(staff).select_for_update().filter(pk=asset_id).first()
        if not asset:
            return error("This relocation is unavailable.", 404)
        allowed = next_action(asset, staff)
        declining = data["action"] == Action.DECLINED and allowed in (Action.HOD, Action.ASSETS)
        if not allowed or (data["action"] != allowed and not declining):
            return error("This action is unavailable for the current stage or campus. Refresh the queue.", 409)
        fields = {}
        if declining:
            fields["rejected"] = True
        else:
            fields["status"] = TRANSITIONS[(asset.status, staff.job_post)][1]
            if fields["status"] == Status.COMPLETED:
                fields["completed_at"] = timezone.now()
        # The expected-state filter also protects development databases without row locks.
        changed = Asset.objects.filter(pk=asset.pk, status=asset.status, rejected=False).update(**fields)
        if not changed:
            return error("Another staff member already updated this request.", 409)
        record_event(asset, staff, data["action"], data["note"])
        asset.refresh_from_db()
    return JsonResponse(serialize(asset, staff))


def csv_value(value):
    value = str(value or "")
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r", "\n")) else value


@never_cache
@require_GET
def report(request):
    staff = get_employee(request)
    if not staff:
        return error("Sign in to download reports.", 401)
    if staff.job_post not in REPORT_ROLES:
        return error("Only ICT and Asset Management can download reports.", 403)
    form = ReportForm(request.GET)
    if not form.is_valid():
        return form_error(form)
    assets = visible_assets(staff).filter(status__in=COMPLETED, rejected=False)
    search = form.cleaned_data["search"]
    if search:
        matches = Q(name__icontains=search) | Q(serial__icontains=search) | Q(
            source__name__icontains=search
        ) | Q(destination__name__icontains=search) | Q(requester_name__icontains=search)
        reference = search.upper().removeprefix("GR-")
        if reference.isascii() and reference.isdecimal() and len(reference) <= 18:
            matches |= Q(pk=int(reference))
        assets = assets.filter(matches)
    if form.cleaned_data["start"]:
        assets = assets.filter(completed_at__date__gte=form.cleaned_data["start"])
    if form.cleaned_data["end"]:
        assets = assets.filter(completed_at__date__lte=form.cleaned_data["end"])

    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="gzu-completed-relocations.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    checkpoints = (Action.HOD, Action.ASSETS, Action.DEPARTURE, Action.ARRIVAL)
    writer.writerow([
        "Reference", "Asset", "Type", "Brand", "Serial", "Quantity", "Reason", "Source", "Destination",
        "Requested by", "Requester EC", "Requested (Harare)", "Completed (Harare)",
        *(f"{action.label} {column}" for action in checkpoints for column in ("by", "EC", "time (Harare)")),
    ])
    for asset in assets.select_related("source", "destination").prefetch_related("events").order_by("-completed_at", "-id"):
        events = {event.action: event for event in asset.events.all()}
        row = [
            f"GR-{asset.id:05d}", asset.name, asset.asset_type, asset.brand, asset.serial, asset.quantity,
            asset.description, asset.source.name, asset.destination.name, asset.requester_name, asset.requester_ec,
            timezone.localtime(asset.requested_at).isoformat() if asset.requested_at else asset.date_created,
            timezone.localtime(asset.completed_at).isoformat() if asset.completed_at else "",
        ]
        for action in checkpoints:
            event = events.get(action)
            row.extend((event.actor_name, event.actor_ec, timezone.localtime(event.occurred_at).isoformat())
                       if event else ("", "", ""))
        writer.writerow([csv_value(value) for value in row])
    return response


@csrf_exempt
@never_cache
@require_POST
def location(request):
    token = settings.TRACKING_FEED_TOKEN
    if not token:
        return error("The tracking feed is not configured.", 503)
    if not compare_digest(request.headers.get("Authorization", "").encode(), f"Bearer {token}".encode()):
        return error("The tracking feed credential is invalid.", 401)
    form = LocationForm(json_body(request))
    if not form.is_valid():
        return form_error(form)
    data = form.cleaned_data
    if data["recorded_at"] > timezone.now():
        return error("The position time cannot be in the future.")
    with transaction.atomic():
        asset = Asset.objects.select_for_update().filter(
            tracker_id=data["tracker_id"].lower(), status=Status.IN_TRANSIT, rejected=False,
        ).first()
        if not asset:
            return error("No in-transit relocation uses this tracker.", 404)
        after = asset.events.filter(action=Action.DEPARTURE).values_list("occurred_at", flat=True).first()
        if after and data["recorded_at"] < after:
            return error("The position predates the verified departure.", 409)
        changed = Asset.objects.filter(pk=asset.pk, status=Status.IN_TRANSIT).filter(
            Q(location_at__isnull=True) | Q(location_at__lt=data["recorded_at"]),
        ).update(latitude=data["latitude"], longitude=data["longitude"], location_at=data["recorded_at"])
    return JsonResponse({"updated": bool(changed)})
