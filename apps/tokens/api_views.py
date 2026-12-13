"""Tokens App – DRF API Views."""
import datetime
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.utils import timezone
from rest_framework.views import APIView

from apps.core.api.mixins import StaffAPIPermissionMixin, TenantScopedAPIViewMixin
from apps.employees.models import Employee
from apps.tokens.services import issue_lunch_token


class TokenIssueAPIView(StaffAPIPermissionMixin, TenantScopedAPIViewMixin, APIView):
    """POST /api/v1/tokens/issue/"""

    def post(self, request):
        tenant = self.get_tenant()
        today = timezone.localdate()
        date_str = request.data.get("date")
        target_date = today
        if date_str and (request.user.is_superuser or getattr(request.user, "is_admin_role", False)):
            try:
                target_date = datetime.date.fromisoformat(str(date_str))
            except (ValueError, TypeError):
                target_date = today

        employee = get_object_or_404(
            Employee, pk=request.data.get("employee_id"), tenant=tenant, is_active=True
        )
        result = issue_lunch_token(
            tenant=tenant,
            actor=request.user,
            employee=employee,
            target_date=target_date,
            token_qty=int(request.data.get("token_qty") or 0),
            extra_roti=int(request.data.get("extra_roti_qty") or 0),
            extra_sweet=int(request.data.get("extra_sweet_qty") or 0),
            roti_override=bool(request.data.get("roti_override", False)),
        )
        token = result.token
        receipt_url = reverse_lazy("tokens:token_receipt", kwargs={"pk": token.pk})
        return self.created({
            "token_id": token.pk,
            "token_number": token.token_number,
            "employee": employee.full_name,
            "qty": token.token_qty,
            "was_override_update": result.was_override_update,
            "receipt_url": str(receipt_url),
        })
