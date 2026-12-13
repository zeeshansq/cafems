# CafeMS REST API (`/api/v1/`)

All REST API endpoints are mounted under `/api/v1/` via `cafems/api_urls.py`, delegating to per-app `api_urls.py` modules.

## Authentication & Permissions
- Default authentication: Django `SessionAuthentication`.
- Default permission: `IsAuthenticated` (staff endpoints use `StaffAPIPermissionMixin`).
- Tenant scoping: `TenantScopedAPIViewMixin.get_tenant()` resolves `request.tenant`.

## Standard Response Envelopes

### Success
```json
{
  "success": true,
  "data": { ... }
}
```

### Error (`apps.core.api.exceptions.custom_exception_handler`)
```json
{
  "success": false,
  "error": {
    "code": "business_rule_violation",
    "message": "Human-readable explanation",
    "details": {}
  }
}
```

## Available Endpoints
- `GET /api/v1/notifications/unread-count/` — Unread notification & pending request counts.
- `POST /api/v1/notifications/<pk>/read/` — Mark a notification as read.
- `GET /api/v1/pos/employee-lookup/?pno=<query>` — Look up an active employee for POS checkout.
- `POST /api/v1/pos/checkout/` — Atomically process a POS cart sale.
- `POST /api/v1/tokens/issue/` — Issue or override a daily lunch token.
