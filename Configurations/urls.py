from django.conf import settings
from django.contrib import admin
from django.http import FileResponse, Http404
from django.urls import include, path, re_path
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.static import serve


@ensure_csrf_cookie
def angular(request):
    try:
        return FileResponse((settings.ANGULAR_DIST / "index.html").open("rb"), content_type="text/html")
    except FileNotFoundError as exc:
        raise Http404("Build the Angular app or start the Angular development server.") from exc


admin.site.site_header = "GZU Goods Removal Administration"
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("Authentication.urls")),
    path("api/assets/", include("Assets.urls")),
    path("", angular, name="workspace"),
    path("reset-password", angular, name="reset-page"),
    re_path(r"^(?:login|removals|approvals|security-check|status|tracking|reports)/?$", angular),
]

if settings.DEBUG:
    urlpatterns += [
        re_path(
            r"^(?P<path>(?:assets/.*|[\w.-]+\.(?:js|css|ico|png|woff2?|ttf)))$",
            serve,
            {"document_root": settings.ANGULAR_DIST},
        ),
    ]

