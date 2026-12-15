import re
from urllib.parse import parse_qs, urlparse

from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.test import Client, TestCase, override_settings

from Assets.models import Organization
from .models import Employee


@override_settings(REQUIRE_EMAIL_OTP=True)
class StaffAuthenticationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.password = "Best example password 461!"
        cls.staff = User.objects.create_user("test", "person@example.test", cls.password, first_name="Tariro")
        campus = Organization.objects.create(name="Main Campus")
        Employee.objects.create(user=cls.staff, organization=campus, ec="GZU-1")

    def setUp(self):
        cache.clear()
        self.client = Client(enforce_csrf_checks=True)
        self.client.get("/api/auth/employee/")
        self.csrf = self.client.cookies["csrftoken"].value

    def post(self, endpoint, data):
        return self.client.post(f"/api/auth/{endpoint}/", data, content_type="application/json",
                                HTTP_X_CSRFTOKEN=self.csrf)

    def test_login_requires_csrf_and_verification_code(self):
        data = {"email": self.staff.email, "password": self.password}
        self.assertEqual(self.client.post("/api/auth/rest/login/", data, content_type="application/json").status_code, 403)
        self.assertTrue(self.post("rest/login", data).json()["verification_required"])
        self.assertIsNone(self.client.get("/api/auth/employee/").json()["employee"])
        code = re.search(r"\b[0-9]{6}\b", mail.outbox[-1].body).group()
        wrong = "999999" if code != "999999" else "111111"
        self.assertEqual(self.post("verify", {"code": wrong}).status_code, 401)
        self.assertEqual(self.post("verify", {"code": code}).json()["employee"]["ec"], "GZU-1")
        self.assertEqual(self.client.get("/api/auth/employee/").json()["employee"]["email"], self.staff.email)
        self.csrf = self.client.cookies["csrftoken"].value
        self.assertEqual(self.post("verify", {"code": code}).status_code, 410)
        self.assertEqual(self.post("logout", {}).status_code, 200)
        self.assertEqual(self.client.get("/api/assets/removal").status_code, 401)

    def test_reset_link_changes_password_and_can_only_be_used_once(self):
        self.assertEqual(self.post("password-reset", {"email": "missing@example.test"}).status_code, 200)
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(self.post("password-reset", {"email": self.staff.email}).status_code, 200)
        params = parse_qs(urlparse(mail.outbox[-1].body.split()[-1]).query)
        data = {"uid": params["uid"][0], "token": params["token"][0], "password": "Another example passphrase 73!"}
        self.assertEqual(self.post("password-reset/confirm", data).status_code, 200)
        self.assertEqual(self.post("password-reset/confirm", data).status_code, 400)
        self.staff.refresh_from_db()
        self.assertTrue(self.staff.check_password(data["password"]))
