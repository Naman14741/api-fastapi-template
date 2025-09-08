import io
import logging
import math
import uuid
from datetime import datetime

import pandas as pd
from fastapi import UploadFile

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
    ProjectCreate,
    ProjectCreateEnhanced,
    ProjectCreateResponse,
    ProjectDuplicateCheck,
    ProjectFilters,
    ProjectHistoryCreate,
    ProjectHistoryResponse,
    ProjectHistoryUpdate,
    ProjectResponse,
    ProjectTaskCreate,
    ProjectTaskResponse,
    ProjectTaskUpdate,
    ProjectUpdate,
    URLValidationResult,
)
from api.src.projects.utils import (
    ALL_COLUMNS,
    IMPORT_SESSIONS,
    REQUIRED_COLUMNS,
    VALID_PROJECT_STATUS,
    enhanced_row_validation,
    validate_url,
)

logger = logging.getLogger(__name__)


# ===== Project Service =====
class ProjectService:
    """Service layer for project operations."""

    def __init__(self, repository: ProjectRepository):
        self.repository = repository

    async def create_project(
        self, project_data: ProjectCreate, user_id: str
    ) -> ProjectResponse:
        """Create a new project."""
        project = await self.repository.create(project_data, user_id)
        return ProjectResponse.model_validate(project)

    async def create_project_enhanced(
        self, project_data: ProjectCreateEnhanced, user_id: str
    ) -> ProjectCreateResponse:
        """Create a new project with enhanced validation."""
        # Check for duplicates
        duplicate_check = await self.repository.check_duplicate(
            project_data.name, project_data.gg_trend_url
        )

        # Validate URL
        url_validation = await self._validate_url(project_data.gg_trend_url)

        if duplicate_check["is_duplicate"]:
            duplicate_info = ProjectDuplicateCheck(
                is_duplicate=True,
                duplicate_type=(
                    "name" if duplicate_check["duplicate_by_name"] else "link"
                ),
                existing_project_id=(
                    duplicate_check["existing_by_name"].id
                    if duplicate_check["existing_by_name"]
                    else duplicate_check["existing_by_url"].id
                ),
                existing_project_name=(
                    duplicate_check["existing_by_name"].name
                    if duplicate_check["existing_by_name"]
                    else duplicate_check["existing_by_url"].name
                ),
                message=f"Project with {'name' if duplicate_check['duplicate_by_name'] else 'URL'} already exists",
            )
            return ProjectCreateResponse(
                success=False,
                project=None,
                duplicate_check=duplicate_info,
                url_validation=url_validation,
                message="Project creation failed due to duplicate",
            )

        # Create project
        try:
            project_create_data = ProjectCreate(
                name=project_data.name,
                gg_trend_url=project_data.gg_trend_url,
                introduction=project_data.introduction,
                commission_policy=project_data.commission_policy,
                reward_policy=project_data.reward_policy,
                other_policy=project_data.other_policy,
                traffic_info=project_data.traffic_info,
                stop_reason=project_data.stop_reason,
                status_project=project_data.status_project,
                start_date=project_data.start_date,
            )

            project = await self.repository.create(project_create_data, user_id)
            project_response = ProjectResponse.model_validate(project)

            return ProjectCreateResponse(
                success=True,
                project=project_response,
                duplicate_check=None,
                url_validation=url_validation,
                message="Project created successfully",
            )
        except Exception as e:
            logger.error(f"Error creating project: {e}")
            return ProjectCreateResponse(
                success=False,
                project=None,
                duplicate_check=None,
                url_validation=url_validation,
                message=f"Error creating project: {str(e)}",
            )

    async def get_project(self, project_id: uuid.UUID) -> ProjectResponse:
        """Get project by ID."""
        project = await self.repository.get_by_id(project_id)
        return ProjectResponse.model_validate(project)

    async def get_all_projects(self) -> list[ProjectResponse]:
        """Get all projects."""
        projects = await self.repository.get_all()
        return [ProjectResponse.model_validate(project) for project in projects]

    async def get_filtered_and_paginated_projects(
        self,
        filters: ProjectFilters,
    ) -> PaginatedProjectResponse:
        """Get projects with filters and pagination."""
        projects, total_count = (
            await self.repository.get_all_with_filters_and_pagination(filters)
        )

        # Convert to response models
        project_responses = [
            ProjectResponse.model_validate(project) for project in projects
        ]

        # Calculate pagination info
        total_pages = math.ceil(total_count / filters.limit) if total_count > 0 else 0

        return PaginatedProjectResponse(
            items=project_responses,
            total_items=total_count,
            page=filters.page,
            limit=filters.limit,
            total_pages=total_pages,
        )

    async def update_project(
        self, project_id: uuid.UUID, project_data: ProjectUpdate, user_id: str
    ) -> ProjectResponse:
        """Update project by ID."""
        project = await self.repository.update(project_id, project_data, user_id)
        return ProjectResponse.model_validate(project)

    async def delete_project(self, project_id: uuid.UUID) -> DeleteProjectResponse:
        """Delete project by ID."""
        try:
            await self.repository.delete(project_id)
            return DeleteProjectResponse(
                message="Project deleted successfully", success=True
            )
        except Exception as e:
            logger.error(f"Error deleting project {project_id}: {e}")
            return DeleteProjectResponse(
                message=f"Error deleting project: {str(e)}", success=False
            )

    async def bulk_delete_projects(
        self, request: BulkDeleteRequest
    ) -> BulkDeleteResponse:
        """Bulk delete projects."""
        result = await self.repository.bulk_delete(request.ids)
        return BulkDeleteResponse(results=result["results"])

    async def _validate_url(self, url: str) -> URLValidationResult:
        """Validate URL accessibility."""
        try:
            validation_result = await validate_url(url)
            return URLValidationResult(
                is_valid=validation_result["is_valid"],
                status_code=validation_result.get("status_code"),
                error_message=validation_result.get("error_message"),
                response_time=validation_result.get("response_time"),
            )
        except Exception as e:
            return URLValidationResult(is_valid=False, error_message=str(e))

    async def export_projects_to_excel(
        self, request: ExportProjectsRequest
    ) -> ExportProjectsResponse:
        """Export projects to Excel file."""
        try:
            # Get all projects or specific projects
            if request.project_ids:
                project_ids = [
                    uuid.UUID(pid.strip()) for pid in request.project_ids.split(",")
                ]
                projects = []
                for pid in project_ids:
                    try:
                        project = await self.repository.get_by_id(pid)
                        projects.append(project)
                    except Exception:
                        continue
            else:
                projects = await self.repository.get_all()

            # Convert to DataFrame
            data = []
            for project in projects:
                row = {
                    "ID": str(project.id),
                    "Name": project.name,
                    "Status": project.status_project,
                    "Link": project.gg_trend_url,
                }

                # Add optional fields based on field mapping
                if (
                    request.field_mapping.project_staff_name
                    and project.project_staff_id
                ):
                    row["Project Staff"] = str(project.project_staff_id)
                if request.field_mapping.start_date and project.start_date:
                    row["Start Date"] = project.start_date.strftime("%Y-%m-%d")
                if request.field_mapping.update_date and project.update_date:
                    row["Update Date"] = project.update_date.strftime("%Y-%m-%d")
                if (
                    request.field_mapping.commission_policy
                    and project.commission_policy
                ):
                    row["Commission Policy"] = project.commission_policy
                if request.field_mapping.reward_policy and project.reward_policy:
                    row["Reward Policy"] = project.reward_policy
                if request.field_mapping.other_policy and project.other_policy:
                    row["Other Policy"] = project.other_policy
                if request.field_mapping.traffic_info and project.traffic_info:
                    row["Traffic Info"] = project.traffic_info
                if (
                    request.field_mapping.withdrawal_status
                    and project.withdrawal_status
                ):
                    row["Withdrawal Status"] = project.withdrawal_status
                if request.field_mapping.run_approval and project.run_approval:
                    row["Run Approval"] = project.run_approval
                if request.field_mapping.introduction and project.introduction:
                    row["Introduction"] = project.introduction
                if (
                    request.field_mapping.evaluation_reason
                    and project.evaluation_reason
                ):
                    row["Evaluation Reason"] = project.evaluation_reason
                if (
                    request.field_mapping.score_pre_run_check
                    and project.score_pre_run_check
                ):
                    row["Score Pre Run Check"] = project.score_pre_run_check
                if request.field_mapping.leader_note and project.leader_note:
                    row["Leader Note"] = project.leader_note
                if (
                    request.field_mapping.score_post_test_run_summary
                    and project.score_post_test_run_summary
                ):
                    row["Score Post Test Run Summary"] = (
                        project.score_post_test_run_summary
                    )
                if request.field_mapping.run_level and project.run_level:
                    row["Run Level"] = float(project.run_level)
                if request.field_mapping.stop_reason and project.stop_reason:
                    row["Stop Reason"] = project.stop_reason
                if request.field_mapping.note and project.note:
                    row["Note"] = project.note
                if (
                    request.field_mapping.type_import_project
                    and project.type_import_project
                ):
                    row["Type Import Project"] = project.type_import_project
                if (
                    request.field_mapping.id_ai_extracted_project
                    and project.id_ai_extracted_project
                ):
                    row["AI Extracted Project ID"] = project.id_ai_extracted_project

                data.append(row)

            # Create Excel file
            df = pd.DataFrame(data)
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                df.to_excel(writer, sheet_name="Projects", index=False)

            output.seek(0)
            content = output.getvalue()

            return ExportProjectsResponse(
                content=content,
                headers={
                    "Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    "Content-Disposition": "attachment; filename=projects_export.xlsx",
                },
            )
        except Exception as e:
            logger.error(f"Error exporting projects: {e}")
            raise

    async def import_excel_file(self, file: UploadFile) -> ImportExcelResponse:
        """Import projects from Excel file."""
        try:
            # Read Excel file
            content = await file.read()
            df = pd.read_excel(io.BytesIO(content))

            # Generate session ID
            session_id = str(uuid.uuid4())

            # Validate and process rows
            validated_data = []
            summary = {"total": 0, "valid": 0, "invalid": 0, "errors": []}

            for index, row in df.iterrows():
                summary["total"] += 1
                try:
                    validated_row = enhanced_row_validation(
                        row, ALL_COLUMNS, REQUIRED_COLUMNS, VALID_PROJECT_STATUS
                    )
                    validated_data.append(validated_row)
                    summary["valid"] += 1
                except Exception as e:
                    summary["invalid"] += 1
                    summary["errors"].append(f"Row {index + 2}: {str(e)}")

            # Store in session
            IMPORT_SESSIONS[session_id] = {
                "data": validated_data,
                "summary": summary,
                "created_at": datetime.now(),
            }

            return ImportExcelResponse(
                status="success",
                message=f"File processed successfully. {summary['valid']} valid rows, {summary['invalid']} invalid rows.",
                session_id=session_id,
                total_rows=summary["total"],
                list_data=validated_data,
                summary=summary,
            )
        except Exception as e:
            logger.error(f"Error importing Excel file: {e}")
            return ImportExcelResponse(
                status="error",
                message=f"Error processing file: {str(e)}",
                session_id="",
                total_rows=0,
                list_data=[],
                summary={"total": 0, "valid": 0, "invalid": 0, "errors": [str(e)]},
            )

    async def verify_import_session(
        self, request: ImportVerifyRequest
    ) -> ImportVerifyResponse:
        """Verify import session data."""
        session_data = IMPORT_SESSIONS.get(request.session_id)
        if not session_data:
            return ImportVerifyResponse(
                success=False,
                message="Session not found or expired",
                session_id=request.session_id,
                summary={"total": 0, "valid": 0, "invalid": 0},
                data=[],
            )

        return ImportVerifyResponse(
            success=True,
            message="Session verified successfully",
            session_id=request.session_id,
            summary=session_data["summary"],
            data=session_data["data"],
        )

    async def bulk_create_from_session(
        self, request: ImportBulkCreateRequest
    ) -> ImportBulkCreateResponse:
        """Bulk create projects from session data."""
        session_data = IMPORT_SESSIONS.get(request.session_id)
        if not session_data:
            return ImportBulkCreateResponse(
                success=False,
                message="Session not found or expired",
                session_id=request.session_id,
                summary={"total": 0, "success": 0, "error": 0},
                results=[],
            )

        results = []
        success_count = 0
        error_count = 0

        for row in session_data["data"]:
            if request.create_only_success and row.get("status") != "success":
                continue

            try:
                # Create project data
                project_data = ProjectCreate(
                    name=row["name"],
                    gg_trend_url=row["gg_trend_url"],
                    introduction=row.get("introduction"),
                    commission_policy=row.get("commission_policy"),
                    reward_policy=row.get("reward_policy"),
                    other_policy=row.get("other_policy"),
                    traffic_info=row.get("traffic_info"),
                    stop_reason=row.get("stop_reason"),
                    status_project=row.get("status_project", "Đang tìm hiểu"),
                    start_date=row.get("start_date"),
                )

                # Create project (using a mock user_id for now)
                project = await self.repository.create(project_data, "system")

                results.append(
                    {
                        "row": row,
                        "success": True,
                        "project_id": str(project.id),
                        "message": "Project created successfully",
                    }
                )
                success_count += 1
            except Exception as e:
                results.append(
                    {
                        "row": row,
                        "success": False,
                        "error": str(e),
                        "message": f"Error creating project: {str(e)}",
                    }
                )
                error_count += 1

        return ImportBulkCreateResponse(
            success=True,
            message=f"Bulk creation completed. {success_count} successful, {error_count} failed.",
            session_id=request.session_id,
            summary={
                "total": len(session_data["data"]),
                "success": success_count,
                "error": error_count,
            },
            results=results,
        )


# ===== Project History Service =====
class ProjectHistoryService:
    """Service layer for project history operations."""

    def __init__(self, repository: ProjectHistoryRepository):
        self.repository = repository

    async def create_history(
        self, history_data: ProjectHistoryCreate
    ) -> ProjectHistoryResponse:
        """Create a new project history record."""
        history = await self.repository.create(history_data)
        return ProjectHistoryResponse.model_validate(history)

    async def get_history(self, history_id: uuid.UUID) -> ProjectHistoryResponse:
        """Get project history by ID."""
        history = await self.repository.get_by_id(history_id)
        return ProjectHistoryResponse.model_validate(history)

    async def get_all_histories(self) -> list[ProjectHistoryResponse]:
        """Get all project histories."""
        histories = await self.repository.get_all()
        return [ProjectHistoryResponse.model_validate(history) for history in histories]

    async def get_histories_by_project(
        self, project_id: uuid.UUID
    ) -> list[ProjectHistoryResponse]:
        """Get project histories by project ID."""
        histories = await self.repository.get_by_project_id(project_id)
        return [ProjectHistoryResponse.model_validate(history) for history in histories]

    async def update_history(
        self, history_id: uuid.UUID, history_data: ProjectHistoryUpdate
    ) -> ProjectHistoryResponse:
        """Update project history by ID."""
        history = await self.repository.update(history_id, history_data)
        return ProjectHistoryResponse.model_validate(history)

    async def delete_history(self, history_id: uuid.UUID) -> None:
        """Delete project history by ID."""
        await self.repository.delete(history_id)


# ===== Project Account Service =====
class ProjectAccountService:
    """Service layer for project account operations."""

    def __init__(self, repository: ProjectAccountRepository):
        self.repository = repository

    async def create_account(
        self, account_data: ProjectAccountCreate, user_id: str
    ) -> ProjectAccountResponse:
        """Create a new project account."""
        account = await self.repository.create(account_data, user_id)
        return ProjectAccountResponse.model_validate(account)

    async def get_account(self, account_id: uuid.UUID) -> ProjectAccountResponse:
        """Get project account by ID."""
        account = await self.repository.get_by_id(account_id)
        return ProjectAccountResponse.model_validate(account)

    async def get_all_accounts(self) -> list[ProjectAccountResponse]:
        """Get all project accounts."""
        accounts = await self.repository.get_all()
        return [ProjectAccountResponse.model_validate(account) for account in accounts]

    async def get_accounts_by_project(
        self, project_id: uuid.UUID
    ) -> list[ProjectAccountResponse]:
        """Get project accounts by project ID."""
        accounts = await self.repository.get_by_project_id(project_id)
        return [ProjectAccountResponse.model_validate(account) for account in accounts]

    async def update_account(
        self, account_id: uuid.UUID, account_data: ProjectAccountUpdate, user_id: str
    ) -> ProjectAccountResponse:
        """Update project account by ID."""
        account = await self.repository.update(account_id, account_data, user_id)
        return ProjectAccountResponse.model_validate(account)

    async def delete_account(self, account_id: uuid.UUID) -> None:
        """Delete project account by ID."""
        await self.repository.delete(account_id)


# ===== Project Task Service =====
class ProjectTaskService:
    """Service layer for project task operations."""

    def __init__(self, repository: ProjectTaskRepository):
        self.repository = repository

    async def create_task(
        self, task_data: ProjectTaskCreate, user_id: str
    ) -> ProjectTaskResponse:
        """Create a new project task."""
        task = await self.repository.create(task_data, user_id)
        return ProjectTaskResponse.model_validate(task)

    async def get_task(self, task_id: uuid.UUID) -> ProjectTaskResponse:
        """Get project task by ID."""
        task = await self.repository.get_by_id(task_id)
        return ProjectTaskResponse.model_validate(task)

    async def get_all_tasks(self) -> list[ProjectTaskResponse]:
        """Get all project tasks."""
        tasks = await self.repository.get_all()
        return [ProjectTaskResponse.model_validate(task) for task in tasks]

    async def get_tasks_by_project(
        self, project_id: uuid.UUID
    ) -> list[ProjectTaskResponse]:
        """Get project tasks by project ID."""
        tasks = await self.repository.get_by_project_id(project_id)
        return [ProjectTaskResponse.model_validate(task) for task in tasks]

    async def update_task(
        self, task_id: uuid.UUID, task_data: ProjectTaskUpdate, user_id: str
    ) -> ProjectTaskResponse:
        """Update project task by ID."""
        task = await self.repository.update(task_id, task_data, user_id)
        return ProjectTaskResponse.model_validate(task)

    async def delete_task(self, task_id: uuid.UUID) -> None:
        """Delete project task by ID."""
        await self.repository.delete(task_id)
