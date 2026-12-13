"""Core API & Exception Handler Tests."""
import pytest
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.test import APIRequestFactory

from apps.core.api.exceptions import custom_exception_handler
from apps.core.exceptions import BusinessRuleError, NotFoundError


def test_custom_exception_handler_formats_cafems_error():
    factory = APIRequestFactory()
    request = factory.get("/api/v1/test/")
    exc = BusinessRuleError("Cutoff passed", details={"cutoff": "14:00"})
    response = custom_exception_handler(exc, {"request": request, "view": None})

    assert response.status_code == 422
    assert response.data == {
        "success": False,
        "error": {
            "code": "business_rule_violation",
            "message": "Cutoff passed",
            "details": {"cutoff": "14:00"},
        },
    }


def test_custom_exception_handler_formats_not_found_error():
    exc = NotFoundError("Missing item")
    response = custom_exception_handler(exc, {"view": None})

    assert response.status_code == 404
    assert response.data["success"] is False
    assert response.data["error"]["code"] == "not_found"


def test_custom_exception_handler_wraps_drf_validation_error():
    exc = DRFValidationError({"field": ["This field is required."]})
    response = custom_exception_handler(exc, {"view": None})

    assert response.status_code == 400
    assert response.data["success"] is False
    assert response.data["error"]["message"] == "Validation failed."
    assert "field" in response.data["error"]["details"]
