"""Requests App – Business Logic Services."""
from django.db import transaction
from django.utils import timezone

from apps.core.exceptions import NotFoundError
from apps.notifications.models import NotificationType
from apps.notifications.services import create_notification
from .models import RequestStatus, TokenOpenCloseRequest


@transaction.atomic
def acknowledge_request(tenant, pk, actor):
    """Acknowledge a pending open/close request and notify the employee."""
    req = TokenOpenCloseRequest.objects.filter(
        pk=pk, tenant=tenant, status=RequestStatus.PENDING
    ).select_related("employee__user").first()
    if not req:
        raise NotFoundError(f"Pending request #{pk} not found.")

    req.status = RequestStatus.ACKNOWLEDGED
    req.acknowledged_by = actor
    req.acknowledged_at = timezone.now()
    req.save(update_fields=["status", "acknowledged_by", "acknowledged_at"])

    if req.employee.user:
        create_notification(
            tenant=tenant,
            recipient=req.employee.user,
            notification_type=NotificationType.REQUEST_ACKNOWLEDGED,
            title=f"Request {req.get_request_type_display()} Acknowledged",
            message=(
                f"Your {req.get_request_type_display().lower()} request for "
                f"{req.date_range_start} – {req.date_range_end} has been acknowledged."
            ),
            link="/requests/my/",
            actor=actor,
        )
    return req


@transaction.atomic
def reject_request(tenant, pk, actor, reason=""):
    """Reject a pending open/close request with a reason and notify the employee."""
    req = TokenOpenCloseRequest.objects.filter(
        pk=pk, tenant=tenant, status=RequestStatus.PENDING
    ).select_related("employee__user").first()
    if not req:
        raise NotFoundError(f"Pending request #{pk} not found.")

    clean_reason = (reason or "").strip()
    req.status = RequestStatus.REJECTED
    req.acknowledged_by = actor
    req.acknowledged_at = timezone.now()
    req.rejection_reason = clean_reason
    req.save(update_fields=["status", "acknowledged_by", "acknowledged_at", "rejection_reason"])

    if req.employee.user:
        create_notification(
            tenant=tenant,
            recipient=req.employee.user,
            notification_type=NotificationType.REQUEST_REJECTED,
            title="Request Rejected",
            message=(
                f"Your {req.get_request_type_display().lower()} request has been rejected. "
                f"Reason: {clean_reason or 'Not specified'}"
            ),
            link="/requests/my/",
            actor=actor,
        )
    return req
