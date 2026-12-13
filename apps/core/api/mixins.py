"""Shared DRF API Mixins for CafeMS `/api/v1/` endpoints."""
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response


class StaffAPIPermissionMixin:
    """Restrict API access to staff, admin, or superuser accounts."""

    permission_classes = [IsAuthenticated]

    def check_permissions(self, request):
        super().check_permissions(request)
        user = request.user
        if not (user.is_superuser or getattr(user, "is_admin_role", False) or getattr(user, "is_cafe_staff", False)):
            self.permission_denied(request, message="Staff or Admin privileges required.")


class TenantScopedAPIViewMixin:
    """Provide tenant resolution and consistent JSON success envelopes."""

    def get_tenant(self):
        return getattr(self.request, "tenant", None)

    @staticmethod
    def ok(data=None, status_code=status.HTTP_200_OK):
        return Response({"success": True, "data": data}, status=status_code)

    @staticmethod
    def created(data=None):
        return Response({"success": True, "data": data}, status=status.HTTP_201_CREATED)
