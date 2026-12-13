from django.contrib import admin
from django.urls import include, path
from django.views.static import serve

from mmmoney import views


HTDOCS = "htdocs"

urlpatterns = [
    path("accounts/oauth/", views.oauth, name="oauth"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("admin/", admin.site.urls),
    *(
        path(name, serve, {"document_root": HTDOCS, "path": name})
        for name in (
            "favicon.ico",
            "favicon.png",
            "icon.svg",
            "apple-touch-icon.png",
            "icon-192.png",
            "icon-512.png",
            "icon-maskable-512.png",
            "manifest.json",
        )
    ),
    path("", include("mmmoney.resources")),
]
