from fastapi import APIRouter, Depends, HTTPException, Query, status, Body
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from app.core.database import get_session
from app.services import PolicyService, SandboxService
from app.api.schemas import (
    ConnectionEvaluationRequest,
    ConnectionEvaluationResponse,
    PolicyRuleCreate, PolicyRuleUpdate, PolicyRuleResponse,
    SandboxCreate, SandboxUpdate, SandboxResponse,
    ExecutionCreate, ExecutionResponse,
    AuditLogResponse, PaginatedResponse,
    KeycloakRealmImport, KeycloakRealmImportResponse,
)
from app.models import SandboxStatus, PolicyAction

router = APIRouter(prefix="/api/v1", tags=["sandboxes", "policies", "executions", "audit", "keycloak"])


# Policy Endpoints
@router.post("/policies", response_model=PolicyRuleResponse, status_code=status.HTTP_201_CREATED)
async def create_policy(policy: PolicyRuleCreate, session: AsyncSession = Depends(get_session)) -> PolicyRuleResponse:
    service = PolicyService(session)
    return await service.create_policy(policy.model_dump())


@router.get("/policies", response_model=PaginatedResponse)
async def list_policies(
    session: AsyncSession = Depends(get_session),
    page: int = 1,
    page_size: int = 50,
) -> PaginatedResponse:
    service = PolicyService(session)
    return await service.list_policies(page, page_size)


@router.get("/policies/{policy_id}", response_model=PolicyRuleResponse)
async def get_policy(policy_id: int, session: AsyncSession = Depends(get_session)) -> PolicyRuleResponse:
    service = PolicyService(session)
    policy = await service.get_policy(policy_id)
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return policy


@router.patch("/policies/{policy_id}", response_model=PolicyRuleResponse)
async def update_policy(policy_id: int, updates: PolicyRuleUpdate, session: AsyncSession = Depends(get_session)) -> PolicyRuleResponse:
    service = PolicyService(session)
    policy = await service.update_policy(policy_id, updates.model_dump(exclude_unset=True))
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return policy


@router.delete("/policies/{policy_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_policy(policy_id: int, session: AsyncSession = Depends(get_session)) -> None:
    service = PolicyService(session)
    await service.delete_policy(policy_id)


# Sandbox Endpoints
@router.post("/sandboxes", response_model=SandboxResponse, status_code=status.HTTP_201_CREATED)
async def create_sandbox(sandbox: SandboxCreate, session: AsyncSession = Depends(get_session)) -> SandboxResponse:
    service = SandboxService(session)
    return await service.create_sandbox(sandbox.name, sandbox.policy_id, sandbox.config)


@router.get("/sandboxes", response_model=PaginatedResponse)
async def list_sandboxes(
    session: AsyncSession = Depends(get_session),
    page: int = 1,
    page_size: int = 50,
) -> PaginatedResponse:
    service = SandboxService(session)
    return await service.list_sandboxes(page, page_size)


@router.get("/sandboxes/{sandbox_id}", response_model=SandboxResponse)
async def get_sandbox(sandbox_id: str, session: AsyncSession = Depends(get_session)) -> SandboxResponse:
    service = SandboxService(session)
    sandbox = await service.get_sandbox(sandbox_id)
    if not sandbox:
        raise HTTPException(status_code=404, detail="Sandbox not found")
    return sandbox


@router.post("/sandboxes/{sandbox_id}/start", response_model=SandboxResponse)
async def start_sandbox(sandbox_id: str, session: AsyncSession = Depends(get_session)) -> SandboxResponse:
    service = SandboxService(session)
    return await service.start_sandbox(sandbox_id)


@router.post("/sandboxes/{sandbox_id}/stop", response_model=SandboxResponse)
async def stop_sandbox(sandbox_id: str, session: AsyncSession = Depends(get_session)) -> SandboxResponse:
    service = SandboxService(session)
    return await service.stop_sandbox(sandbox_id)


@router.post("/sandboxes/{sandbox_id}/terminate", response_model=SandboxResponse)
async def terminate_sandbox(sandbox_id: str, session: AsyncSession = Depends(get_session)) -> SandboxResponse:
    service = SandboxService(session)
    return await service.terminate_sandbox(sandbox_id)


@router.patch("/sandboxes/{sandbox_id}", response_model=SandboxResponse)
async def update_sandbox(sandbox_id: str, updates: SandboxUpdate, session: AsyncSession = Depends(get_session)) -> SandboxResponse:
    service = SandboxService(session)
    sandbox = await service.update_sandbox(sandbox_id, updates.model_dump(exclude_unset=True))
    if not sandbox:
        raise HTTPException(status_code=404, detail="Sandbox not found")
    return sandbox


# Execution Endpoints
@router.post("/sandboxes/{sandbox_id}/execute", response_model=ExecutionResponse, status_code=status.HTTP_201_CREATED)
async def execute_command(
    sandbox_id: str,
    command: str,
    args: Optional[List[str]] = Body(None),
    session: AsyncSession = Depends(get_session),
) -> ExecutionResponse:
    service = SandboxService(session)
    return await service.execute_command(sandbox_id, command, args)


@router.post("/sandboxes/{sandbox_id}/evaluate-connection", response_model=ConnectionEvaluationResponse)
async def evaluate_connection(
    sandbox_id: str,
    request: ConnectionEvaluationRequest,
    session: AsyncSession = Depends(get_session),
) -> ConnectionEvaluationResponse:
    """Evaluate a network connection request against sandbox's policy."""
    service = SandboxService(session)
    return await service.evaluate_connection(sandbox_id, request)


@router.get("/sandboxes/{sandbox_id}/executions", response_model=PaginatedResponse)
async def list_executions(
    sandbox_id: str,
    session: AsyncSession = Depends(get_session),
    page: int = 1,
    page_size: int = 50,
) -> PaginatedResponse:
    service = SandboxService(session)
    return await service.list_executions(sandbox_id, page, page_size)


@router.get("/sandboxes/{sandbox_id}/executions/{execution_id}", response_model=ExecutionResponse)
async def get_execution(
    sandbox_id: str,
    execution_id: int,
    session: AsyncSession = Depends(get_session),
) -> ExecutionResponse:
    service = SandboxService(session)
    execution = await service.get_execution(sandbox_id, execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")
    return ExecutionResponse.model_validate(execution)


@router.get("/audit", response_model=PaginatedResponse)
async def list_audit_logs(
    session: AsyncSession = Depends(get_session),
    page: int = 1,
    page_size: int = 50,
) -> PaginatedResponse:
    from sqlalchemy import select, func, desc
    from app.models import AuditLog

    total = await session.scalar(
        select(func.count()).select_from(AuditLog)
    )
    result = await session.execute(
        select(AuditLog).order_by(desc(AuditLog.timestamp)).offset((page - 1) * page_size).limit(page_size)
    )
    logs = result.scalars().all()
    total_pages = (total + page_size - 1) // page_size
    return PaginatedResponse(
        items=[AuditLogResponse.model_validate(l) for l in logs],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


# Keycloak Realm Import Endpoint
@router.post("/keycloak/import-realm", response_model=KeycloakRealmImportResponse, status_code=status.HTTP_200_OK)
async def import_keycloak_realm(
    payload: KeycloakRealmImport = Body(),
    session: AsyncSession = Depends(get_session),
) -> KeycloakRealmImportResponse:
    """Import Keycloak realm from the exported realm-export.json file.

    This endpoint reads the Keycloak realm export JSON and imports it into
    the running Keycloak instance via the Admin API. This is useful for
    initial setup or realm configuration updates.

    The realm-export.json file is expected at
    /var/lib/alan-portfolio/workspaces/ryan/tensor-engine-ryan-vo/keycloak/realm-export.json.
    """
    from pathlib import Path
    import json
    import httpx

    from app.core.config import get_settings

    settings = get_settings()

    # Read the realm export file
    realm_file = Path("/var/lib/alan-portfolio/workspaces/ryan/tensor-engine-ryan-vo/keycloak/realm-export.json")
    if not realm_file.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Keycloak realm export file not found",
        )

    realm_data = json.loads(realm_file.read_text())

    # Import via Keycloak Admin API
    keycloak_url = settings.KEYCLOAK_URL.rstrip("/")
    realm_to_import = payload.realm_name or settings.KEYCLOAK_REALM

    async with httpx.AsyncClient() as client:
        # Check if realm already exists
        auth_header = ""
        if settings.KEYCLOAK_CLIENT_SECRET:
            auth_header = f"Bearer {settings.KEYCLOAK_CLIENT_SECRET}"

        check_resp = await client.get(
            f"{keycloak_url}/admin/realms/{realm_to_import}",
            headers={"Authorization": auth_header} if auth_header else {},
        )

        if payload.override or check_resp.status_code != 200:
            # Import the realm (this will create or replace)
            import_resp = await client.post(
                f"{keycloak_url}/admin/realms",
                json=realm_data,
                headers={
                    "Content-Type": "application/json",
                },
            )
            if import_resp.status_code not in (200, 201):
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Failed to import Keycloak realm: {import_resp.text}",
                )
        # else: realm exists and override is false; return success as-is

    return KeycloakRealmImportResponse(
        success=True,
        imported_realm=realm_to_import,
        message=f"Keycloak realm '{realm_to_import}' imported successfully",
    )

from fastapi import APIRouter
from app.core.telemetry import get_tracer_provider

traces_router = APIRouter(prefix="/traces", tags=["observability"])


@traces_router.post("/export", status_code=200)
async def export_traces_for_supervisor() -> dict:
    """Export current traces for supervisor OTLP consumption.

    This endpoint allows a supervisor process to retrieve OTLP-exportable
    trace data. The format is compatible with the OCSF trace-profile schema
    for trace.uid correlation.
    """
    from app.core.telemetry import get_current_trace_context
    context = get_current_trace_context()
    return {
        "trace_id": context["trace_id"],
        "span_id": context["span_id"],
        "trace_state": context["trace_state"],
        "trace_uid": f"{context["trace_id"]}-{context["span_id"]}",
        "export_status": "success",
    }
