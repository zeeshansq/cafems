"""Notifications App – REST API URLs."""
from django.urls import path
from .views import MarkReadView, UnreadCountView

app_name = "notifications_api"

urlpatterns = [
    path("unread-count/", UnreadCountView.as_view(), name="unread_count"),
    path("<int:pk>/read/", MarkReadView.as_view(), name="mark_read"),
]
