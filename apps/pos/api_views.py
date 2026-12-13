"""POS App – DRF API Views."""
from rest_framework.views import APIView

from apps.core.api.mixins import StaffAPIPermissionMixin, TenantScopedAPIViewMixin
from apps.pos.models import PaymentMethod
from apps.pos.services import lookup_active_employee, process_pos_checkout


class POSEmployeeLookupAPIView(StaffAPIPermissionMixin, TenantScopedAPIViewMixin, APIView):
    """GET /api/v1/pos/employee-lookup/?pno=<query>"""

    def get(self, request):
        data = lookup_active_employee(self.get_tenant(), request.query_params.get("pno", ""))
        return self.ok(data)


class POSCheckoutAPIView(StaffAPIPermissionMixin, TenantScopedAPIViewMixin, APIView):
    """POST /api/v1/pos/checkout/"""

    def post(self, request):
        result = process_pos_checkout(
            tenant=self.get_tenant(),
            user=request.user,
            cart_items=request.data.get("items", []),
            payment_method=request.data.get("payment_method", PaymentMethod.CASH),
            amount_paid=request.data.get("amount_paid", 0),
            buyer_id=request.data.get("buyer_id"),
        )
        return self.created(result)
