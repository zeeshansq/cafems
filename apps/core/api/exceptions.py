"""Centralized DRF Exception Handler for CafeMS."""
import logging
from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from apps.core.exceptions import CafeMSError

logger = logging.getLogger("cafems.api")


def custom_exception_handler(exc, context):
    """
    Return a uniform JSON error envelope across all `/api/v1/` endpoints:
    {
        "success": false,
        "error": {
            "code": "<machine_code>",
            "message": "<human_readable_message>",
            "details": <optional_dict_or_list>
        }
    }
    """
    if isinstance(exc, CafeMSError):
        payload = {
            "success": False,
            "error": {
                "code": exc.code,
                "message": exc.message,
            },
        }
        if exc.details is not None:
            payload["error"]["details"] = exc.details
        return Response(payload, status=exc.status_code)

    if isinstance(exc, Http404):
        return Response(
            {
                "success": False,
                "error": {
                    "code": "not_found",
                    "message": "Requested resource was not found.",
                },
            },
            status=status.HTTP_404_NOT_FOUND,
        )

    if isinstance(exc, DjangoPermissionDenied):
        return Response(
            {
                "success": False,
                "error": {
                    "code": "permission_denied",
                    "message": str(exc) or "You do not have permission to perform this action.",
                },
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    response = drf_exception_handler(exc, context)
    if response is not None:
        code = getattr(exc, "default_code", "api_error")
        if isinstance(exc, APIException):
            code = exc.get_codes() if isinstance(exc.get_codes(), str) else "validation_error"

        message = "Request failed."
        details = None
        if isinstance(response.data, dict):
            if "detail" in response.data:
                message = str(response.data["detail"])
            else:
                message = "Validation failed."
                details = response.data
        elif isinstance(response.data, list):
            message = str(response.data[0]) if response.data else message
            details = response.data

        payload = {
            "success": False,
            "error": {
                "code": code,
                "message": message,
            },
        }
        if details is not None:
            payload["error"]["details"] = details
        response.data = payload
        return response

    view = context.get("view")
    logger.exception("Unhandled API exception in %s", view.__class__.__name__ if view else "unknown")
    return Response(
        {
            "success": False,
            "error": {
                "code": "server_error",
                "message": "An unexpected internal error occurred.",
            },
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
