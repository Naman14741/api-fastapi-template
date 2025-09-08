import uuid
from typing import Optional

from fastapi import APIRouter, Depends, File, Query, Request, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from api.core.database import get_session
from api.core.logging import get_logger
from api.src.projects.repository import (
    ProjectAccountRepository,
    ProjectHistoryRepository,
    ProjectRepository,
    ProjectTaskRepository,
)
from api.src.projects.schemas import (
    BulkDeleteRequest,
    BulkDeleteResponse,
    DeleteProjectResponse,
    ExportProjectsRequest,
    ExportProjectsResponse,
    ImportBulkCreateRequest,
    ImportBulkCreateResponse,
    ImportExcelResponse,
    ImportVerifyRequest,
    ImportVerifyResponse,
    PaginatedProjectResponse,
    ProjectAccountCreate,
    ProjectAccountResponse,
    ProjectAccountUpdate,
    ProjectCreateEnhanced,
    ProjectCreateResponse,
    ProjectFilters,
    ProjectHistoryCreate,
    ProjectHistoryResponse,
    ProjectHistoryUpdate,
    ProjectResponse,
    ProjectTaskCreate,
    ProjectTaskResponse,
    ProjectTaskUpdate,
    ProjectUpdate,
)
from api.src.projects.service import (
    ProjectAccountService,
    ProjectHistoryService,
    ProjectService,
    ProjectTaskService,
)

# Set up logger for this module
logger = get_logger(__name__)

router = APIRouter()


# ===== Project Dependencies =====
def get_project_service(session: AsyncSession = Depends(get_session)) -> ProjectService:
    """Dependency for getting project service instance."""
    repository = ProjectRepository(session)
    return ProjectService(repository)


# ===== Project History Dependencies =====
def get_project_history_service(
    session: AsyncSession = Depends(get_session),
) -> ProjectHistoryService:
    """Dependency for getting project history service instance."""
    repository = ProjectHistoryRepository(session)
    return ProjectHistoryService(repository)


# ===== Project Account Dependencies =====
def get_project_account_service(
    session: AsyncSession = Depends(get_session),
) -> ProjectAccountService:
    """Dependency for getting project account service instance."""
    repository = ProjectAccountRepository(session)
    return ProjectAccountService(repository)


# ===== Project Task Dependencies =====
def get_project_task_service(
    session: AsyncSession = Depends(get_session),
) -> ProjectTaskService:
    """Dependency for getting project task service instance."""
    repository = ProjectTaskRepository(session)
    return ProjectTaskService(repository)


# ===== Project Routes =====
@router.get("", response_model=PaginatedProjectResponse, tags=["projects"])
async def get_all_projects(
    request: Request,
    status_project: Optional[str] = Query(None, description="Filter by project status"),
    project_staff_id: Optional[uuid.UUID] = Query(
        None, description="Filter by project staff ID"
    ),
    status_data: Optional[str] = Query(None, description="Filter by data status"),
    update_date: Optional[str] = Query(
        None, description="Filter by update date, format YYYY-MM"
    ),
    search_name: Optional[str] = Query(None, description="Search by project name"),
    search_link: Optional[str] = Query(None, description="Search by link or note"),
    page: int = Query(1, ge=1, description="Current page"),
    limit: int = Query(10, ge=1, le=100, description="Number of projects per page"),
    service: ProjectService = Depends(get_project_service),
) -> PaginatedProjectResponse:
    """Get all projects with filters and pagination."""
    # Extract user ID from request (implement your authentication logic here)
    user_id = "system"  # Replace with actual user ID extraction

    filters = ProjectFilters(
        status_project=status_project,
        status_data=status_data,
        project_staff_id=project_staff_id,
        update_date=update_date,
        search_name=search_name,
        search_link=search_link,
        page=page,
        limit=limit,
    )

    return await service.get_filtered_and_paginated_projects(filters)


@router.get("/{project_id}", response_model=ProjectResponse, tags=["projects"])
async def get_project(
    project_id: uuid.UUID,
    service: ProjectService = Depends(get_project_service),
) -> ProjectResponse:
    """Get project by ID."""
    return await service.get_project(project_id)


@router.post(
    "",
    response_model=ProjectCreateResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["projects"],
)
async def create_project(
    project_data: ProjectCreateEnhanced,
    request: Request,
    service: ProjectService = Depends(get_project_service),
) -> ProjectCreateResponse:
    """Create a new project with enhanced validation."""
    # Extract user ID from request (implement your authentication logic here)
    user_id = "system"  # Replace with actual user ID extraction

    return await service.create_project_enhanced(project_data, user_id)


@router.patch("/{project_id}", response_model=ProjectResponse, tags=["projects"])
async def update_project(
    project_id: uuid.UUID,
    project_data: ProjectUpdate,
    request: Request,
    service: ProjectService = Depends(get_project_service),
) -> ProjectResponse:
    """Update project by ID."""
    # Extract user ID from request (implement your authentication logic here)
    user_id = "system"  # Replace with actual user ID extraction

    return await service.update_project(project_id, project_data, user_id)


@router.delete("/bulk-delete", response_model=BulkDeleteResponse, tags=["projects"])
async def delete_projects(
    request: BulkDeleteRequest,
    service: ProjectService = Depends(get_project_service),
) -> BulkDeleteResponse:
    """Bulk delete projects."""
    return await service.bulk_delete_projects(request)


@router.delete("/{project_id}", response_model=DeleteProjectResponse, tags=["projects"])
async def delete_project(
    project_id: uuid.UUID,
    service: ProjectService = Depends(get_project_service),
) -> DeleteProjectResponse:
    """Delete project by ID."""
    return await service.delete_project(project_id)


# ===== Export/Import Routes =====
@router.get(
    "/export-excel", response_model=ExportProjectsResponse, tags=["export-import"]
)
async def export_projects_with_data_options(
    project_ids: Optional[str] = Query(
        None,
        description="Project IDs to export (comma-separated, e.g., '1,2,3'). If not provided, all projects will be exported.",
    ),
    project_staff_name: bool = Query(False, description="Include project staff name"),
    start_date: bool = Query(False, description="Include project start date"),
    update_date: bool = Query(False, description="Include project update date"),
    commission_policy: bool = Query(False, description="Include commission policy"),
    reward_policy: bool = Query(False, description="Include reward policy"),
    other_policy: bool = Query(False, description="Include other policy"),
    traffic_info: bool = Query(False, description="Include traffic information"),
    withdrawal_status: bool = Query(False, description="Include withdrawal status"),
    run_approval: bool = Query(False, description="Include run approval status"),
    introduction: bool = Query(False, description="Include project introduction"),
    evaluation_reason: bool = Query(False, description="Include evaluation reason"),
    score_pre_run_check: bool = Query(False, description="Include pre-run check score"),
    leader_note: bool = Query(False, description="Include leader notes"),
    score_post_test_run_summary: bool = Query(
        False, description="Include post-test summary score"
    ),
    run_level: bool = Query(False, description="Include run level score"),
    stop_reason: bool = Query(False, description="Include stop reason"),
    note: bool = Query(False, description="Include general notes"),
    type_import_project: bool = Query(True, description="Include import project type"),
    id_ai_extracted_project: bool = Query(
        False, description="Include AI extracted project ID"
    ),
    service: ProjectService = Depends(get_project_service),
) -> ExportProjectsResponse:
    """Export projects to Excel with customizable field selection."""
    from api.src.projects.schemas import ExportFieldMapping

    field_mapping = ExportFieldMapping(
        project_staff_name=project_staff_name,
        start_date=start_date,
        update_date=update_date,
        commission_policy=commission_policy,
        reward_policy=reward_policy,
        other_policy=other_policy,
        traffic_info=traffic_info,
        withdrawal_status=withdrawal_status,
        run_approval=run_approval,
        introduction=introduction,
        evaluation_reason=evaluation_reason,
        score_pre_run_check=score_pre_run_check,
        leader_note=leader_note,
        score_post_test_run_summary=score_post_test_run_summary,
        run_level=run_level,
        stop_reason=stop_reason,
        note=note,
        type_import_project=type_import_project,
        id_ai_extracted_project=id_ai_extracted_project,
    )

    export_request = ExportProjectsRequest(
        project_ids=project_ids, field_mapping=field_mapping
    )

    return await service.export_projects_to_excel(export_request)


@router.post(
    "/import-excel", response_model=ImportExcelResponse, tags=["export-import"]
)
async def import_excel(
    file: UploadFile = File(..., description="Excel file to import"),
    service: ProjectService = Depends(get_project_service),
) -> ImportExcelResponse:
    """Import projects from Excel file."""
    return await service.import_excel_file(file)


@router.post(
    "/import-verify", response_model=ImportVerifyResponse, tags=["export-import"]
)
async def verify_import_data(
    request: ImportVerifyRequest,
    service: ProjectService = Depends(get_project_service),
) -> ImportVerifyResponse:
    """Verify imported data from session."""
    return await service.verify_import_session(request)


@router.post(
    "/import-bulk", response_model=ImportBulkCreateResponse, tags=["export-import"]
)
async def bulk_create_from_session(
    request: ImportBulkCreateRequest,
    service: ProjectService = Depends(get_project_service),
) -> ImportBulkCreateResponse:
    """Bulk create projects from verified session."""
    return await service.bulk_create_from_session(request)


# ===== Project History Routes =====
@router.get(
    "/histories", response_model=list[ProjectHistoryResponse], tags=["project-history"]
)
async def get_all_histories(
    service: ProjectHistoryService = Depends(get_project_history_service),
) -> list[ProjectHistoryResponse]:
    """Get all project histories."""
    return await service.get_all_histories()


@router.get(
    "/histories/{history_id}",
    response_model=ProjectHistoryResponse,
    tags=["project-history"],
)
async def get_history(
    history_id: uuid.UUID,
    service: ProjectHistoryService = Depends(get_project_history_service),
) -> ProjectHistoryResponse:
    """Get project history by ID."""
    return await service.get_history(history_id)


@router.get(
    "/{project_id}/histories",
    response_model=list[ProjectHistoryResponse],
    tags=["project-history"],
)
async def get_histories_by_project(
    project_id: uuid.UUID,
    service: ProjectHistoryService = Depends(get_project_history_service),
) -> list[ProjectHistoryResponse]:
    """Get project histories by project ID."""
    return await service.get_histories_by_project(project_id)


@router.post(
    "/histories",
    response_model=ProjectHistoryResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["project-history"],
)
async def create_history(
    history_data: ProjectHistoryCreate,
    service: ProjectHistoryService = Depends(get_project_history_service),
) -> ProjectHistoryResponse:
    """Create a new project history record."""
    return await service.create_history(history_data)


@router.patch(
    "/histories/{history_id}",
    response_model=ProjectHistoryResponse,
    tags=["project-history"],
)
async def update_history(
    history_id: uuid.UUID,
    history_data: ProjectHistoryUpdate,
    service: ProjectHistoryService = Depends(get_project_history_service),
) -> ProjectHistoryResponse:
    """Update project history by ID."""
    return await service.update_history(history_id, history_data)


@router.delete(
    "/histories/{history_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["project-history"],
)
async def delete_history(
    history_id: uuid.UUID,
    service: ProjectHistoryService = Depends(get_project_history_service),
) -> None:
    """Delete project history by ID."""
    await service.delete_history(history_id)


# ===== Project Account Routes =====
@router.get(
    "/accounts", response_model=list[ProjectAccountResponse], tags=["project-accounts"]
)
async def get_all_accounts(
    service: ProjectAccountService = Depends(get_project_account_service),
) -> list[ProjectAccountResponse]:
    """Get all project accounts."""
    return await service.get_all_accounts()


@router.get(
    "/accounts/{account_id}",
    response_model=ProjectAccountResponse,
    tags=["project-accounts"],
)
async def get_account(
    account_id: uuid.UUID,
    service: ProjectAccountService = Depends(get_project_account_service),
) -> ProjectAccountResponse:
    """Get project account by ID."""
    return await service.get_account(account_id)


@router.get(
    "/{project_id}/accounts",
    response_model=list[ProjectAccountResponse],
    tags=["project-accounts"],
)
async def get_accounts_by_project(
    project_id: uuid.UUID,
    service: ProjectAccountService = Depends(get_project_account_service),
) -> list[ProjectAccountResponse]:
    """Get project accounts by project ID."""
    return await service.get_accounts_by_project(project_id)


@router.post(
    "/accounts",
    response_model=ProjectAccountResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["project-accounts"],
)
async def create_account(
    account_data: ProjectAccountCreate,
    request: Request,
    service: ProjectAccountService = Depends(get_project_account_service),
) -> ProjectAccountResponse:
    """Create a new project account."""
    # Extract user ID from request (implement your authentication logic here)
    user_id = "system"  # Replace with actual user ID extraction

    return await service.create_account(account_data, user_id)


@router.patch(
    "/accounts/{account_id}",
    response_model=ProjectAccountResponse,
    tags=["project-accounts"],
)
async def update_account(
    account_id: uuid.UUID,
    account_data: ProjectAccountUpdate,
    request: Request,
    service: ProjectAccountService = Depends(get_project_account_service),
) -> ProjectAccountResponse:
    """Update project account by ID."""
    # Extract user ID from request (implement your authentication logic here)
    user_id = "system"  # Replace with actual user ID extraction

    return await service.update_account(account_id, account_data, user_id)


@router.delete(
    "/accounts/{account_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["project-accounts"],
)
async def delete_account(
    account_id: uuid.UUID,
    service: ProjectAccountService = Depends(get_project_account_service),
) -> None:
    """Delete project account by ID."""
    await service.delete_account(account_id)


# ===== Project Task Routes =====
@router.get("/tasks", response_model=list[ProjectTaskResponse], tags=["project-tasks"])
async def get_all_tasks(
    service: ProjectTaskService = Depends(get_project_task_service),
) -> list[ProjectTaskResponse]:
    """Get all project tasks."""
    return await service.get_all_tasks()


@router.get(
    "/tasks/{task_id}", response_model=ProjectTaskResponse, tags=["project-tasks"]
)
async def get_task(
    task_id: uuid.UUID,
    service: ProjectTaskService = Depends(get_project_task_service),
) -> ProjectTaskResponse:
    """Get project task by ID."""
    return await service.get_task(task_id)


@router.get(
    "/{project_id}/tasks",
    response_model=list[ProjectTaskResponse],
    tags=["project-tasks"],
)
async def get_tasks_by_project(
    project_id: uuid.UUID,
    service: ProjectTaskService = Depends(get_project_task_service),
) -> list[ProjectTaskResponse]:
    """Get project tasks by project ID."""
    return await service.get_tasks_by_project(project_id)


@router.post(
    "/tasks",
    response_model=ProjectTaskResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["project-tasks"],
)
async def create_task(
    task_data: ProjectTaskCreate,
    request: Request,
    service: ProjectTaskService = Depends(get_project_task_service),
) -> ProjectTaskResponse:
    """Create a new project task."""
    # Extract user ID from request (implement your authentication logic here)
    user_id = "system"  # Replace with actual user ID extraction

    return await service.create_task(task_data, user_id)


@router.patch(
    "/tasks/{task_id}", response_model=ProjectTaskResponse, tags=["project-tasks"]
)
async def update_task(
    task_id: uuid.UUID,
    task_data: ProjectTaskUpdate,
    request: Request,
    service: ProjectTaskService = Depends(get_project_task_service),
) -> ProjectTaskResponse:
    """Update project task by ID."""
    # Extract user ID from request (implement your authentication logic here)
    user_id = "system"  # Replace with actual user ID extraction

    return await service.update_task(task_id, task_data, user_id)


@router.delete(
    "/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["project-tasks"]
)
async def delete_task(
    task_id: uuid.UUID,
    service: ProjectTaskService = Depends(get_project_task_service),
) -> None:
    """Delete project task by ID."""
    await service.delete_task(task_id)
