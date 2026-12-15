from datetime import timedelta

from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.utils import timezone

from Authentication.models import Employee
from .models import Asset, Organization


@override_settings(REQUIRE_EMAIL_OTP=False, TRACKING_FEED_TOKEN="test-feed-token")
class RelocationWorkflowTests(TestCase):
    password = "Test passphrase for workflow 84"
    removal = "/api/assets/removal"

    @classmethod
    def setUpTestData(cls):
        cls.source = Organization.objects.create(name="Main Campus")
        cls.destination = Organization.objects.create(name="Receiving Campus")
        cls.outside = Organization.objects.create(name="Other Campus")
        cls.staff = {}
        for label, role, campus in [
            ("ict", "collector", cls.source), ("hod", "hod", cls.source),
            ("assets", "assets", cls.source), ("gate_out", "security", cls.source),
            ("gate_in", "security", cls.destination), ("other", "security", cls.outside),
        ]:
            user = User.objects.create_user(label, f"{label}@example.test", cls.password, first_name=label.title())
            cls.staff[label] = Employee.objects.create(user=user, job_post=role, organization=campus, ec=f"EC-{label}")

    def setUp(self):
        cache.clear()

    def post(self, path, data, **headers):
        return self.client.post(path, data, content_type="application/json", **headers)

    def submit(self, **fields):
        self.client.force_login(self.staff["ict"].user)
        return self.post(self.removal, {
            "name": "Cisco Catalyst", "asset_type": "Network switch", "serial": "SW-102", "quantity": 2,
            "destination": self.destination.pk, "description": "Lab installation", **fields,
        })

    def confirm(self, user, pk, action, **data):
        staff = self.staff[user]
        self.client.force_login(staff.user)
        return self.post(f"{self.removal}/{pk}/action", {
            "action": action, "ec": staff.ec, "password": self.password, "inspected": True, **data,
        })

    def test_workflow_enforces_roles_campuses_credentials_and_order(self):
        self.assertEqual(self.client.get(self.removal).status_code, 401)
        self.assertEqual(self.submit(destination=self.source.pk).status_code, 400)
        created = self.submit(source=self.outside.pk, status="delivered", requester_name="Forged")
        self.assertEqual(created.status_code, 201)
        row = created.json()
        pk = row["id"]
        self.assertEqual((row["source"], row["status"], row["requester"], row["quantity"]),
                         ("Main Campus", "collected", "Ict", 2))
        self.assertEqual(self.confirm("assets", pk, "assets").status_code, 409)
        self.assertEqual(self.confirm("ict", pk, "hod").status_code, 403)
        self.assertEqual(self.confirm("hod", pk, "hod", password="invalid").status_code, 403)
        self.assertEqual(self.confirm("hod", pk, "hod", ec="wrong").status_code, 403)
        self.assertEqual(self.confirm("hod", pk, "hod").json()["status"], "approved_hod_first")
        self.assertEqual(self.confirm("assets", pk, "assets").json()["status"], "approved_hod")
        self.assertEqual(self.confirm("other", pk, "departure").status_code, 404)
        self.assertEqual(self.confirm("gate_in", pk, "departure").status_code, 409)
        self.assertEqual(self.confirm("gate_out", pk, "departure", inspected=False).status_code, 400)
        self.assertEqual(self.confirm("gate_out", pk, "departure").json()["status"], "security_source")
        self.assertEqual(self.confirm("gate_out", pk, "arrival").status_code, 409)
        completed = self.confirm("gate_in", pk, "arrival").json()
        self.assertEqual(completed["status"], "delivered")
        self.assertEqual(completed["current_location"], "Receiving Campus")
        self.assertEqual([entry["action"] for entry in completed["events"]],
                         ["requested", "hod", "assets", "departure", "arrival"])
        self.assertEqual(self.confirm("gate_in", pk, "arrival").status_code, 409)
        self.assertEqual(self.client.get("/api/assets/report").status_code, 403)
        self.client.force_login(self.staff["assets"].user)
        report = self.client.get("/api/assets/report", {"search": row["reference"]})
        self.assertEqual(report.status_code, 200)
        self.assertIn(b"EC-gate_in", report.content)
        self.assertIn(b"SW-102", report.content)
        self.assertNotIn(b"SW-102", self.client.get("/api/assets/report", {"search": "unknown"}).content)

    def test_tracker_rejects_stale_fixes_and_allows_reuse_after_arrival(self):
        created = self.submit(tracker_id="Tracker-01").json()
        pk = created["id"]
        self.assertEqual(self.submit(tracker_id="tracker-01").status_code, 409)
        self.confirm("hod", pk, "hod")
        self.confirm("assets", pk, "assets")
        coords = {"tracker_id": "TRACKER-01", "latitude": -20.10246, "longitude": 30.812345}
        url = "/api/assets/location"
        headers = {"HTTP_AUTHORIZATION": "Bearer test-feed-token"}
        time = timezone.now()
        self.assertEqual(self.post(url, {**coords, "recorded_at": time.isoformat()}).status_code, 401)
        self.assertEqual(self.post(url, {**coords, "recorded_at": time.isoformat()}, **headers).status_code, 404)
        self.confirm("gate_out", pk, "departure")
        self.assertEqual(self.post(url, {**coords, "recorded_at": (time - timedelta(minutes=1)).isoformat()}, **headers).status_code, 409)
        fix = {**coords, "recorded_at": timezone.now().isoformat()}
        self.assertEqual(self.post(url, fix, **headers).json(), {"updated": True})
        self.assertEqual(self.post(url, fix, **headers).json(), {"updated": False})
        self.assertEqual(self.confirm("gate_in", pk, "arrival").json()["location"]["latitude"], "-20.102460")
        self.assertEqual(self.submit(tracker_id="tracker-01").status_code, 201)

    def test_legacy_workflow_and_decline_are_preserved(self):
        asset = Asset.objects.create(name="Existing transfer", serial="LEGACY-1", description="Legacy request",
                                     source=self.source, destination=self.destination, status="approved_assets",
                                     specs=["Legacy specification"])
        self.assertEqual(self.confirm("hod", asset.pk, "hod").json()["status"], "approved_hod")
        pending = self.submit().json()
        self.assertEqual(self.confirm("hod", pending["id"], "declined").status_code, 400)
        rejected = self.confirm("hod", pending["id"], "declined", note="Incorrect destination")
        self.assertEqual(rejected.json()["status"], "declined")
        self.assertEqual(rejected.json()["events"][-1]["note"], "Incorrect destination")
        self.assertEqual(self.confirm("hod", pending["id"], "hod").status_code, 409)
