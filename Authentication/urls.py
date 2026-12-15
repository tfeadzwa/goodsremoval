from django.urls import path

from . import views

urlpatterns = [
    path("employee/", views.employee),
    path("rest/login/", views.sign_in),
    path("verify/", views.verify),
    path("logout/", views.sign_out),
    path("password-reset/", views.reset_request),
    path("password-reset/confirm/", views.reset_confirm),
]
