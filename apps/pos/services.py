"""POS App – Business Logic Services."""
import uuid
from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.db.models import Q
from django.urls import reverse_lazy
from django.utils import timezone

from apps.core.exceptions import BusinessRuleError, NotFoundError, ValidationError
from apps.employees.models import Employee
from apps.menu.models import TeaItem
from .models import PaymentMethod, TeaItemSale


def lookup_active_employee(tenant, query):
    """Look up an active employee by P-Number, register number, or name."""
    pno = (query or "").strip()
    if not pno:
        raise ValidationError("Please enter a P-Number.")

    employee = (
        Employee.objects.filter(tenant=tenant, is_active=True)
        .filter(
            Q(pno__iexact=pno)
            | Q(pno__icontains=pno)
            | Q(register_number__iexact=pno)
            | Q(full_name__icontains=pno)
        )
        .select_related("department", "user")
        .first()
    )
    if not employee:
        raise NotFoundError(f"No active employee found for '{pno}'.")

    name_parts = employee.full_name.split()
    initials = "".join(p[0].upper() for p in name_parts[:2]) if name_parts else "EM"

    return {
        "found": True,
        "id": employee.id,
        "pno": employee.pno or "N/A",
        "full_name": employee.full_name,
        "email": employee.email or (employee.user.email if employee.user else ""),
        "designation": employee.designation or "Employee",
        "department": employee.department.name if employee.department else "General",
        "category": employee.get_category_display(),
        "membership_type": employee.get_membership_type_display(),
        "membership_status": employee.membership_status,
        "initials": initials,
        "photo_url": employee.photo.url if employee.photo else None,
    }


@transaction.atomic
def process_pos_checkout(tenant, user, cart_items, payment_method=PaymentMethod.CASH, amount_paid=0, buyer_id=None):
    """Validate cart and payment, then atomically record TeaItemSale rows."""
    if not cart_items:
        raise ValidationError("Cart is empty.")

    buyer = None
    if buyer_id:
        buyer = Employee.objects.filter(pk=buyer_id, tenant=tenant, is_active=True).first()
    is_walk_in = buyer is None

    resolved_items = []
    total = Decimal("0.00")
    for item_data in cart_items:
        item_id = item_data.get("id")
        item = TeaItem.objects.filter(pk=item_id, tenant=tenant, is_available=True).first()
        if not item:
            continue
        try:
            qty = int(item_data.get("qty", 1))
        except (TypeError, ValueError):
            raise ValidationError(f"Invalid quantity for item '{item.name}'.")
        if qty <= 0:
            raise ValidationError(f"Quantity for item '{item.name}' must be at least 1.")
        item_total = item.price * qty
        total += item_total
        resolved_items.append((item, qty, item_total))

    if not resolved_items:
        raise ValidationError("No valid available items in cart.")

    try:
        amount_paid_dec = Decimal(str(amount_paid or 0))
    except (InvalidOperation, ValueError, TypeError):
        amount_paid_dec = Decimal("0.00")

    if amount_paid_dec <= 0 or amount_paid_dec < total:
        raise BusinessRuleError(
            f"Checkout restricted: Amount paid (PKR {amount_paid_dec:.2f}) must be greater than or equal to total bill (PKR {total:.2f})."
        )

    change_dec = max(Decimal("0.00"), amount_paid_dec - total)
    change = float(change_dec)
    order_ref = f"ORD-{uuid.uuid4().hex[:8].upper()}"
    today = timezone.localdate()

    created_sales = []
    for item, qty, item_total in resolved_items:
        sale = TeaItemSale.objects.create(
            tenant=tenant,
            date=today,
            item=item,
            quantity=qty,
            unit_price=item.price,
            amount_paid=item_total,
            amount_tendered=amount_paid_dec,
            change_returned=change_dec,
            payment_method=payment_method,
            buyer=buyer,
            is_walk_in=is_walk_in,
            issued_by=user,
            order_reference=order_ref,
        )
        created_sales.append({"id": sale.pk, "item": item.name, "qty": qty})

    receipt_url = f"{reverse_lazy('pos:receipt', kwargs={'order_ref': order_ref})}?paid={amount_paid_dec:.2f}&change={change:.2f}"

    return {
        "status": "ok",
        "order_reference": order_ref,
        "receipt_url": str(receipt_url),
        "sales_count": len(created_sales),
        "total": float(total),
        "amount_paid": float(amount_paid_dec),
        "change": max(0, change),
        "items": created_sales,
        "buyer": buyer.full_name if buyer else "Walk-in Customer",
    }
