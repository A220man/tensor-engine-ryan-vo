# Changelog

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
- `backend/app/core/telemetry.py`: import `BatchSpanProcessor` (was referenced
  in `init_telemetry` but never imported, so OTLP span export raised
  `NameError` at startup whenever `OTEL_EXPORTER_OTLP_ENDPOINT` was set).

### Added
- `backend/tests/test_telemetry_init.py`: covers processor registration with and
  without a configured OTLP endpoint.

## 1.7.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.6.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.5.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.4.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.3.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.2.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.1.0 — work-in-progress checkpoint

### Security
- Fixed command injection vulnerability in `backend/app/services/sandbox.py`: removed dangerous `shell=True` fallback when `FileNotFoundError` occurred during command execution. Commands now always run with `shell=False` using explicit argument lists.

### Added
- `GET /api/v1/sandboxes/{sandbox_id}/executions/{execution_id}` endpoint for retrieving a single execution by ID.
- `SandboxService.get_execution(execution_id)` method to fetch execution with sandbox relationship loaded.

### Changed
- Command execution error handling simplified: `FileNotFoundError` now returns exit code -3 with "Command not found" message instead of attempting shell fallback.

Partial code published for continued development. Known issues: STATUS.md.
## 1.0.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-10-21

### Added
- Sandbox lifecycle management (create, start, stop, terminate)
- Policy engine with network egress and process execution rules
### Changed
- Command execution now runs actual subprocesses instead of simulation
  (backend/app/services/sandbox.py)
- Audit logging with trace correlation (trace_id, span_id)
- OIDC authentication via Keycloak (admin/operator/analyst roles)
- OpenTelemetry instrumentation for FastAPI and SQLAlchemy
- Docker Compose deployment with Keycloak, PostgreSQL, OTel Collector
- CI/CD pipeline (GitHub Actions) with backend and frontend tests
- React + TypeScript + Vite frontend with sandbox/policy/audit UIs
- Health check endpoint
- Comprehensive test suite (12+ backend tests, 3+ frontend tests)

### Security
- Default-deny network policy posture
- HttpOnly SameSite=Strict session cookies
- CSRF protection on state-changing operations
- PKCE for OIDC authorization code flow
- Demo mode restricted to localhost

### Documentation
- README with architecture diagram, API reference, deployment guide
- MIT LICENSE
- CHANGELOG
- .env.example with all configuration options## [1.7.1] - 2026-11-27

### Added
- OTel trace export endpoint `POST /api/v1/traces/export` for supervisor OTLP consumption
- `get_current_trace_context()` function in `backend/app/core/telemetry.py` for W3C tracecontext extraction
- OCSF trace-profile schema compatible `trace_id`, `span_id`, and `trace_state` fields in export response
- Test coverage in `backend/tests/test_traces_export.py` with 4 passing tests

### Changed
- Traces export endpoint now returns actual trace context data instead of `SpanExportResult.SUCCESS`
- Updated `export_traces_for_supervisor` to return `dict` with trace_id, span_id, trace_state, and export_status
### [1.7.2] - 2026-12-12

### Added
- `POST /api/v1/traces/export` now includes `trace_uid` field combining trace_id and span_id for OCSF trace-profile schema compatibility with trace.uid correlation.

