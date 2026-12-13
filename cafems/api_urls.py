"""CafeMS REST API – Root URL Configuration (v1)."""
from django.urls import include, path

urlpatterns = [
    path("notifications/", include("apps.notifications.api_urls")),
    path("pos/", include("apps.pos.api_urls")),
    path("tokens/", include("apps.tokens.api_urls")),
    path("employees/", include("apps.employees.api_urls")),
    path("menu/", include("apps.menu.api_urls")),
    path("requests/", include("apps.requests_app.api_urls")),
    path("billing/", include("apps.billing.api_urls")),
    path("reports/", include("apps.reports.api_urls")),
]
