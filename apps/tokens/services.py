"""Tokens App – Business Logic Services."""
from dataclasses import dataclass

from django.db import transaction

from apps.core.exceptions import BusinessRuleError
from apps.employees.models import AuditLog
from apps.menu.models import DailyLunchEstimate
from apps.notifications.models import NotificationType
from apps.notifications.services import create_notification
from apps.requests_app.models import RequestStatus, RequestType, TokenOpenCloseRequest
from .models import LunchToken, TokenStatus


@dataclass
class TokenIssueResult:
    """Result of issuing or overriding a lunch token."""

    token: LunchToken
    was_override_update: bool


@transaction.atomic
def issue_lunch_token(
    *,
    tenant,
    actor,
    employee,
    target_date,
    token_qty=0,
    extra_roti=0,
    extra_sweet=0,
    roti_override=False,
):
    """Validate eligibility and issue (or override) a lunch token for an employee."""
    estimate = DailyLunchEstimate.objects.filter(tenant=tenant, date=target_date).first()
    is_menu_configured = bool(estimate and estimate.dish_name and estimate.dish_name.strip())

    if not is_menu_configured and not roti_override:
        raise BusinessRuleError(
            f"Issuance Restricted: Daily lunch menu item has not been entered for {target_date}. "
            "Please configure the daily menu before issuing tokens."
        )

    close_req = TokenOpenCloseRequest.objects.filter(
        tenant=tenant,
        employee=employee,
        request_type=RequestType.CLOSE,
        status=RequestStatus.ACKNOWLEDGED,
        date_range_start__lte=target_date,
        date_range_end__gte=target_date,
    ).first()
    if close_req and not roti_override:
        raise BusinessRuleError(
            f"Issuance Restricted: Token service is Closed via Request #{close_req.pk} for "
            f"{employee.full_name} ({close_req.date_range_start} to {close_req.date_range_end}). "
            "Authorize Staff Override to issue."
        )

    if employee.is_roti_open and (token_qty > 0 or extra_sweet > 0) and not roti_override:
        raise BusinessRuleError(
            f"{employee.full_name} is Roti-Open. Authorize staff override to issue Lunch Tokens or Extra Sweet."
        )

    if employee.is_temp_close and not roti_override:
        raise BusinessRuleError(
            f"{employee.full_name} is Temp Close / Closed Today. Authorize staff override."
        )

    existing_token = LunchToken.objects.filter(
        tenant=tenant, employee=employee, date=target_date, status=TokenStatus.ISSUED
    ).first()

    if existing_token:
        if not roti_override:
            raise BusinessRuleError(
                f"Token Already Issued! {employee.full_name} has already received a lunch token today. "
                "Enable override to update."
            )

        existing_token.token_qty = token_qty
        existing_token.extra_roti_qty = extra_roti
        existing_token.extra_sweet_qty = extra_sweet
        existing_token.roti_override = True
        existing_token.save()

        AuditLog.objects.create(
            tenant=tenant,
            actor=actor,
            action="update_existing_token_override",
            model_name="LunchToken",
            object_id=str(existing_token.pk),
            note=(
                f"Overrode/updated token #{existing_token.token_number} for {employee.full_name} on "
                f"{target_date} (Token Qty: {token_qty}, Roti: {extra_roti}, Sweet: {extra_sweet})"
            ),
        )
        return TokenIssueResult(token=existing_token, was_override_update=True)

    if estimate and not estimate.is_locked:
        estimate.is_locked = True
        estimate.save(update_fields=["is_locked"])

    today_issuance_count = LunchToken.objects.filter(tenant=tenant, date=target_date).count()
    token = LunchToken.objects.create(
        tenant=tenant,
        date=target_date,
        employee=employee,
        token_number=today_issuance_count + 1,
        token_qty=token_qty,
        issued_by=actor,
        extra_roti_qty=extra_roti,
        extra_sweet_qty=extra_sweet,
        status=TokenStatus.ISSUED,
        roti_override=roti_override,
        daily_estimate=estimate,
    )

    if roti_override:
        AuditLog.objects.create(
            tenant=tenant,
            actor=actor,
            action="roti_open_override",
            model_name="LunchToken",
            object_id=str(token.pk),
            note=f"Roti-Open override for {employee.full_name} on {target_date}",
        )

    if employee.user:
        create_notification(
            tenant=tenant,
            recipient=employee.user,
            notification_type=NotificationType.SYSTEM,
            title="Lunch Token Issued",
            message=f"Token #{token.token_number} ({token.token_qty} token/s) issued for {target_date}.",
            actor=actor,
        )

    return TokenIssueResult(token=token, was_override_update=False)
