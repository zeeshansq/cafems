"""Tokens App – REST API URLs."""
from django.urls import path
from .api_views import TokenIssueAPIView

app_name = "tokens_api"

urlpatterns = [
    path("issue/", TokenIssueAPIView.as_view(), name="issue"),
]
