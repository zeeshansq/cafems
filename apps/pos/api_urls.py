"""POS App – REST API URLs."""
from django.urls import path
from .api_views import POSCheckoutAPIView, POSEmployeeLookupAPIView

app_name = "pos_api"

urlpatterns = [
    path("employee-lookup/", POSEmployeeLookupAPIView.as_view(), name="employee_lookup"),
    path("checkout/", POSCheckoutAPIView.as_view(), name="checkout"),
]
