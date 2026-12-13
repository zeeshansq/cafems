"""Shared DRF Pagination for CafeMS `/api/v1/` endpoints."""
from rest_framework.pagination import PageNumberPagination


class StandardResultsSetPagination(PageNumberPagination):
    """Standard page-number pagination with configurable `page_size`."""

    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 100
