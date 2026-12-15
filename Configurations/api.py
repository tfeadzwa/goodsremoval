import json

from django.core.cache import cache
from django.http import JsonResponse
from django.utils.crypto import salted_hmac


def error(message, status=400, fields=None):
    payload = {"detail": message}
    if fields:
        payload["fields"] = fields
    return JsonResponse(payload, status=status)


def json_body(request):
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeError):
        return {}
    return data if isinstance(data, dict) else {}


def form_error(form):
    return error("Check the highlighted fields and try again.", fields={
        name: list(messages) for name, messages in form.errors.items()
    })


def limit(request, action, value="", maximum=10, seconds=300, record=True):
    key = salted_hmac("gzu-rate", f"{action}:{request.META.get('REMOTE_ADDR', '')}:{value}").hexdigest()
    if not record:
        return cache.get(key, 0) >= maximum
    if cache.add(key, 1, seconds):
        return False
    try:
        return cache.incr(key) > maximum
    except ValueError:
        return False
