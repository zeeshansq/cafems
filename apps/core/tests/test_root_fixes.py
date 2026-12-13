"""Regression tests for root-cause fixes."""
import datetime
from decimal import Decimal
import pytest

from apps.accounts.tests.factories import UserFactory
from apps.core.exceptions import ValidationError
from apps.core.utils import get_user_employee_profile, parse_date_param, parse_month_param
from apps.menu.models import MenuCategory, TeaItem
from apps.pos.models import PaymentMethod, TeaItemSale
from apps.pos.services import process_pos_checkout


@pytest.mark.django_db
def test_get_user_employee_profile_returns_none_when_missing():
    user = UserFactory()
    assert get_user_employee_profile(user) is None
    assert get_user_employee_profile(None) is None


def test_parse_month_and_date_params():
    default_d = datetime.date(2026, 1, 1)
    assert parse_month_param("2026-08", default=default_d) == datetime.date(2026, 8, 1)
    assert parse_month_param("bad-month", default=default_d) == default_d
    assert parse_date_param("2026-08-15", default=default_d) == datetime.date(2026, 8, 15)
    assert parse_date_param("not-a-date", default=default_d) == default_d


@pytest.mark.django_db
def test_pos_checkout_stores_structured_payment_fields_and_rejects_bad_qty():
    user = UserFactory()
    cat = MenuCategory.objects.create(tenant=user.tenant, name="Tea")
    item = TeaItem.objects.create(tenant=user.tenant, category=cat, name="Chai", price=Decimal("50.00"))

    with pytest.raises(ValidationError):
        process_pos_checkout(
            tenant=user.tenant,
            user=user,
            cart_items=[{"id": item.pk, "qty": "invalid"}],
            payment_method=PaymentMethod.CASH,
            amount_paid=100,
        )

    with pytest.raises(ValidationError):
        process_pos_checkout(
            tenant=user.tenant,
            user=user,
            cart_items=[{"id": item.pk, "qty": 0}],
            payment_method=PaymentMethod.CASH,
            amount_paid=100,
        )

    result = process_pos_checkout(
        tenant=user.tenant,
        user=user,
        cart_items=[{"id": item.pk, "qty": 2}],
        payment_method=PaymentMethod.CASH,
        amount_paid=150,
    )
    sale = TeaItemSale.objects.get(order_reference=result["order_reference"])
    assert sale.amount_tendered == Decimal("150.00")
    assert sale.change_returned == Decimal("50.00")
    assert sale.note == ""
