import logging
import secrets
from datetime import timedelta
from smtplib import SMTPException
from urllib.parse import urlencode

from django import forms
from django.conf import settings
from django.contrib.auth import login, logout
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.db import transaction
from django.http import JsonResponse
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST, require_http_methods

from Configurations.api import error, form_error, json_body, limit
from .models import Employee, LoginChallenge

logger = logging.getLogger(__name__)
ROLE_VALUES = Employee.Role.values


class SignInForm(forms.Form):
    email = forms.EmailField(max_length=254)
    password = forms.CharField(max_length=4096, strip=False)


class ProfileForm(forms.Form):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    phone = forms.CharField(max_length=100, required=False)


class ResetForm(forms.Form):
    uid = forms.IntegerField(min_value=1)
    token = forms.CharField(max_length=100)
    password = forms.CharField(max_length=4096, strip=False)


def get_employee(request):
    if not request.user.is_authenticated:
        return None
    if settings.REQUIRE_EMAIL_OTP and request.session.get("gzu_verified_user") != request.user.pk:
        return None
    return Employee.objects.select_related("user", "organization").filter(
        user=request.user, job_post__in=ROLE_VALUES,
    ).first()


def profile(employee):
    user = employee.user
    return {
        "id": user.id,
        "name": user.get_full_name() or user.get_username(),
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email,
        "ec": employee.ec,
        "role": employee.job_post,
        "role_name": employee.get_job_post_display(),
        "campus": employee.organization_id,
        "campus_name": employee.organization.name,
        "phone": employee.phone,
    }


@never_cache
@ensure_csrf_cookie
@require_http_methods(["GET", "PATCH"])
def employee(request):
    employee = get_employee(request)
    if request.method == "GET":
        return JsonResponse({"employee": profile(employee) if employee else None})
    if not employee:
        return error("Sign in to update your profile.", 401)
    form = ProfileForm(json_body(request))
    if not form.is_valid():
        return form_error(form)
    with transaction.atomic():
        employee.user.first_name = form.cleaned_data["first_name"]
        employee.user.last_name = form.cleaned_data["last_name"]
        employee.user.save(update_fields=["first_name", "last_name"])
        employee.phone = form.cleaned_data["phone"]
        employee.save(update_fields=["phone"])
    return JsonResponse({"employee": profile(employee)})


def challenge_digest(challenge_id, code):
    return salted_hmac("gzu-email-code", f"{challenge_id}:{code}", algorithm="sha256").hexdigest()


@never_cache
@require_POST
def sign_in(request):
    form = SignInForm(json_body(request))
    if not form.is_valid():
        return form_error(form)
    address = form.cleaned_data["email"].lower()
    if limit(request, "sign-in-ip", maximum=25) or limit(request, "sign-in-account", address, 8):
        return error("Too many sign-in attempts. Try again in a few minutes.", 429)

    candidates = list(Employee.objects.select_related("user", "organization").filter(
        user__email__iexact=address, user__is_active=True, job_post__in=ROLE_VALUES,
    )[:2])
    staff = candidates[0] if len(candidates) == 1 else None
    if not staff:
        make_password(form.cleaned_data["password"])
    if not staff or not staff.user.check_password(form.cleaned_data["password"]):
        return error("The email or password is incorrect.", 401)

    if not settings.REQUIRE_EMAIL_OTP:
        login(request, staff.user)
        return JsonResponse({"employee": profile(staff)})

    code = f"{secrets.randbelow(1000000):06d}"
    with transaction.atomic():
        User.objects.select_for_update().get(pk=staff.user_id)
        LoginChallenge.objects.filter(user=staff.user).delete()
        challenge = LoginChallenge.objects.create(user=staff.user, expires_at=timezone.now() + timedelta(minutes=5))
        challenge.digest = challenge_digest(challenge.pk, code)
        challenge.save(update_fields=["digest"])
    try:
        send_mail(
            "Your GZU Goods Removal sign-in code",
            f"Your verification code is {code}. It expires in five minutes.",
            settings.DEFAULT_FROM_EMAIL, [staff.user.email],
        )
    except (OSError, SMTPException):
        challenge.delete()
        logger.exception("Could not send a sign-in code")
        return error("The sign-in code could not be sent. Please try again later.", 503)
    request.session["gzu_challenge"] = challenge.pk
    return JsonResponse({"verification_required": True})


@never_cache
@require_POST
def verify(request):
    challenge_id = request.session.get("gzu_challenge")
    code = json_body(request).get("code")
    if not isinstance(code, str) or len(code) != 6 or not code.isascii() or not code.isdigit():
        return error("Enter the six-digit code from your email.")

    with transaction.atomic():
        challenge = LoginChallenge.objects.select_for_update().filter(
            pk=challenge_id, expires_at__gt=timezone.now(), attempts__lt=5,
        ).first()
        if not challenge:
            return error("The code expired or reached its attempt limit. Sign in again.", 410)
        if not constant_time_compare(challenge.digest, challenge_digest(challenge.pk, code)):
            challenge.attempts += 1
            challenge.save(update_fields=["attempts"])
            return error("That verification code is incorrect.", 401)
        staff = Employee.objects.select_related("user", "organization").filter(
            user_id=challenge.user_id, user__is_active=True, job_post__in=ROLE_VALUES,
        ).first()
        if not staff or not challenge.delete()[0]:
            return error("Sign in again to request a new code.", 401)
    request.session.pop("gzu_challenge", None)
    login(request, staff.user)
    request.session["gzu_verified_user"] = staff.user_id
    return JsonResponse({"employee": profile(staff)})


@never_cache
@require_POST
def sign_out(request):
    logout(request)
    return JsonResponse({"employee": None})


@never_cache
@require_POST
def reset_request(request):
    form = forms.Form(json_body(request))
    form.fields["email"] = forms.EmailField(max_length=254)
    if not form.is_valid():
        return form_error(form)
    address = form.cleaned_data["email"].lower()
    if limit(request, "reset-ip", maximum=15) or limit(request, "reset-account", address, 3):
        return error("Too many reset requests. Try again in a few minutes.", 429)
    users = User.objects.filter(email__iexact=address, is_active=True, employee__job_post__in=ROLE_VALUES)
    for user in users:
        if user.has_usable_password():
            query = urlencode({"uid": user.pk, "token": default_token_generator.make_token(user)})
            url = f"{settings.PUBLIC_APP_URL}{reverse('reset-page')}?{query}"
            try:
                send_mail(
                    "Reset your GZU Goods Removal password",
                    f"A password reset was requested for your account. Open this link within one hour:\n\n{url}",
                    settings.DEFAULT_FROM_EMAIL, [user.email],
                )
            except (OSError, SMTPException):
                logger.exception("Could not send a password reset email")
    return JsonResponse({"detail": "If the account exists, a reset link has been sent."})


@never_cache
@require_POST
def reset_confirm(request):
    form = ResetForm(json_body(request))
    if not form.is_valid():
        return form_error(form)
    data = form.cleaned_data
    if limit(request, "reset-confirm", maximum=15):
        return error("Too many reset attempts. Try again in a few minutes.", 429)
    with transaction.atomic():
        user = User.objects.select_for_update().filter(pk=data["uid"], is_active=True).first()
        if not user or not default_token_generator.check_token(user, data["token"]):
            return error("This password reset link is invalid or has expired.")
        try:
            validate_password(data["password"], user)
        except ValidationError as exc:
            return error("Choose a stronger password.", fields={"password": exc.messages})
        user.set_password(data["password"])
        user.save(update_fields=["password"])
        LoginChallenge.objects.filter(user=user).delete()
    return JsonResponse({"detail": "Your password has been updated. You can now sign in."})
