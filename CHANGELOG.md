# Changelog

## 1.14.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

# Changelog


## 1.14.0 — work-in-progress checkpoint

Added Keycloak realm import functionality.

### Added
- `POST /api/v1/keycloak/import-realm` endpoint for importing Keycloak realms from exported JSON
- `KeycloakRealmImport` and `KeycloakRealmImportResponse` schemas in `backend/app/api/schemas.py`
- Realm import supports `realm_name` override and `override` flag for existing realms

### Changed
- `backend/app/api/routes.py`: Added Keycloak import router tag and endpoint
- `feature-plan.json`: Marked `auth-oidc-keycloak` as `in_progress`

### Known Issues
- Full Keycloak OIDC flow (PKCE, session management, RBA) not yet implemented
- Frontend PKCE login flow not yet connected

Partial code published for continued development. Known issues: STATUS.md.

## 1.12.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.11.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.10.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.9.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.8.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

### Fixed
- `backend/app/core/telemetry.py`: lazy-import `OTLPSpanExporter` to avoid
  `opentelemetry.metrics` cascade failure on Python 3.12/opentelemetry 1.45.2.
- `backend/app/api/routes.py`: `export_traces_for_supervisor` now works when
  no active trace span exists (returns zeroed W3C context).
- `backend/tests/test_traces_export.py`: 4 tests pass, covering trace_id
  format (32 hex), span_id format (16 hex), and export_status.

### Added
- `backend/app/core/telemetry.py`: `get_current_trace_context()` and
  `extract_w3c_context()` functions for OCSF trace_uid correlation.
- `backend/tests/test_traces_export.py`: test suite for the traces export
  endpoint.
