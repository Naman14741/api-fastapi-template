### schemas.py

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


# ===== Pagination Schemas =====
class PaginatedResponse(BaseModel):
    """Base schema for paginated responses."""

    items: list[Any]
    total_items: int
    page: int
    limit: int
    total_pages: int


# ===== Project Schemas =====
class ProjectBase(BaseModel):
    """Base schema for Project data."""

    name: str = Field(..., min_length=1, max_length=255, description="Project name")
    project_staff_id: Optional[uuid.UUID] = Field(None, description="Project staff ID")
    start_date: Optional[date] = Field(None, description="Project start date")
    update_date: Optional[date] = Field(None, description="Project update date")
    status_project: Optional[str] = Field(
        None, max_length=100, description="Project status"
    )
    status_data: Optional[str] = Field(None, max_length=100, description="Data status")
    introduction: Optional[str] = Field(None, description="Project introduction")
    commission_policy: Optional[str] = Field(None, description="Commission policy")
    reward_policy: Optional[str] = Field(None, description="Reward policy")
    other_policy: Optional[str] = Field(None, description="Other policy")
    withdrawal_status: Optional[str] = Field(
        None, max_length=100, description="Withdrawal status"
    )
    traffic_info: Optional[str] = Field(None, description="Traffic information")
    url: Optional[str] = Field(None, max_length=2048, description="Google Trends URL")
    evaluation_reason: Optional[str] = Field(None, description="Evaluation reason")
    score_pre_run_check: Optional[str] = Field(None, description="Pre-run check score")
    run_approval: Optional[str] = Field(
        None, max_length=50, description="Run approval status"
    )
    leader_note: Optional[str] = Field(None, description="Leader notes")
    score_post_test_run_summary: Optional[str] = Field(
        None, description="Post-test summary score"
    )
    run_level: Optional[Decimal] = Field(None, description="Run level score")
    stop_reason: Optional[str] = Field(None, description="Stop reason")
    type_import_project: Optional[str] = Field(
        None, max_length=255, description="Import project type"
    )
    id_ai_extracted_project: Optional[str] = Field(
        None, max_length=255, description="AI extracted project ID"
    )
    note: Optional[str] = Field(None, description="General notes")


class ProjectCreate(ProjectBase):
    """Schema for creating a new project."""

    name: str = Field(..., min_length=1, max_length=255, description="Project name")
    url: str = Field(..., max_length=2048, description="Project link")


class ProjectCreateEnhanced(BaseModel):
    """Enhanced schema for creating a new project with validation."""

    name: str = Field(..., description="Project name")
    url: str = Field(..., description="Project link")

    # Optional fields
    introduction: Optional[str] = Field(None, description="Introduction")
    commission_policy: Optional[str] = Field(None, description="Commission policy")
    reward_policy: Optional[str] = Field(None, description="Reward policy")
    other_policy: Optional[str] = Field(None, description="Other policy")
    traffic_info: Optional[str] = Field(None, description="Traffic information")
    stop_reason: Optional[str] = Field(None, description="Stop reason")

    # Auto-filled fields
    status_project: Optional[str] = Field(
        default="Đang tìm hiểu", description="Status project"
    )
    start_date: Optional[date] = Field(
        default_factory=date.today, description="Start date"
    )


class ProjectUpdate(BaseModel):
    """Schema for updating an existing project."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    project_staff_id: Optional[uuid.UUID] = None
    start_date: Optional[date] = None
    update_date: Optional[date] = None
    status_project: Optional[str] = Field(None, max_length=100)
    status_data: Optional[str] = Field(None, max_length=100)
    introduction: Optional[str] = None
    commission_policy: Optional[str] = None
    reward_policy: Optional[str] = None
    other_policy: Optional[str] = None
    withdrawal_status: Optional[str] = Field(None, max_length=100)
    traffic_info: Optional[str] = None
    url: Optional[str] = Field(None, max_length=2048)
    evaluation_reason: Optional[str] = None
    score_pre_run_check: Optional[str] = None
    run_approval: Optional[str] = Field(None, max_length=50)
    leader_note: Optional[str] = None
    score_post_test_run_summary: Optional[str] = None
    run_level: Optional[Decimal] = None
    stop_reason: Optional[str] = None
    type_import_project: Optional[str] = Field(None, max_length=255)
    id_ai_extracted_project: Optional[str] = Field(None, max_length=255)
    note: Optional[str] = None


class ProjectResponse(ProjectBase):
    """Schema for project responses."""

    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    created_by: Optional[uuid.UUID] = None
    updated_by: Optional[uuid.UUID] = None


class PaginatedProjectResponse(PaginatedResponse):
    """Schema for paginated project responses."""

    items: list[ProjectResponse]


# ===== Project History Schemas =====
class ProjectHistoryBase(BaseModel):
    """Base schema for Project History data."""

    history_action: str = Field(..., max_length=10, description="History action")
    project_id: uuid.UUID = Field(..., description="Project ID")
    name: Optional[str] = Field(None, max_length=255)
    project_staff_id: Optional[uuid.UUID] = None
    start_date: Optional[date] = None
    update_date: Optional[date] = None
    status_project: Optional[str] = Field(None, max_length=100)
    status_data: Optional[str] = Field(None, max_length=100)
    introduction: Optional[str] = None
    commission_policy: Optional[str] = None
    reward_policy: Optional[str] = None
    other_policy: Optional[str] = None
    withdrawal_status: Optional[str] = Field(None, max_length=100)
    traffic_info: Optional[str] = None
    url: Optional[str] = Field(None, max_length=2048)
    evaluation_reason: Optional[str] = None
    score_pre_run_check: Optional[str] = None
    run_approval: Optional[str] = Field(None, max_length=50)
    leader_note: Optional[str] = None
    score_post_test_run_summary: Optional[str] = None
    run_level: Optional[Decimal] = None
    stop_reason: Optional[str] = None
    type_import_project: Optional[str] = Field(None, max_length=255)
    id_ai_extracted_project: Optional[str] = Field(None, max_length=255)
    note: Optional[str] = None


class ProjectHistoryCreate(ProjectHistoryBase):
    """Schema for creating a new project history record."""


class ProjectHistoryUpdate(BaseModel):
    """Schema for updating an existing project history record."""

    history_action: Optional[str] = Field(None, max_length=10)
    project_id: Optional[uuid.UUID] = None
    name: Optional[str] = Field(None, max_length=255)
    project_staff_id: Optional[uuid.UUID] = None
    start_date: Optional[date] = None
    update_date: Optional[date] = None
    status_project: Optional[str] = Field(None, max_length=100)
    status_data: Optional[str] = Field(None, max_length=100)
    introduction: Optional[str] = None
    commission_policy: Optional[str] = None
    reward_policy: Optional[str] = None
    other_policy: Optional[str] = None
    withdrawal_status: Optional[str] = Field(None, max_length=100)
    traffic_info: Optional[str] = None
    url: Optional[str] = Field(None, max_length=2048)
    evaluation_reason: Optional[str] = None
    score_pre_run_check: Optional[str] = None
    run_approval: Optional[str] = Field(None, max_length=50)
    leader_note: Optional[str] = None
    score_post_test_run_summary: Optional[str] = None
    run_level: Optional[Decimal] = None
    stop_reason: Optional[str] = None
    type_import_project: Optional[str] = Field(None, max_length=255)
    id_ai_extracted_project: Optional[str] = Field(None, max_length=255)
    note: Optional[str] = None


class ProjectHistoryResponse(ProjectHistoryBase):
    """Schema for project history responses."""

    model_config = ConfigDict(from_attributes=True)
    history_id: uuid.UUID
    history_timestamp: datetime


# ===== Project Account Schemas =====
class ProjectAccountBase(BaseModel):
    """Base schema for Project Account data."""

    account_name: str = Field(
        ..., min_length=1, max_length=255, description="Account name"
    )
    project_id: uuid.UUID = Field(..., description="Project ID")
    login_url: Optional[str] = Field(None, max_length=2048, description="Login URL")
    project_staff_id: Optional[uuid.UUID] = Field(None, description="Project staff ID")
    digital_staff_id: Optional[uuid.UUID] = Field(None, description="Digital staff ID")
    email_name: Optional[str] = Field(None, max_length=255, description="Email name")
    email_password: Optional[str] = Field(
        None, max_length=255, description="Email password"
    )
    email_recovery: Optional[str] = Field(
        None, max_length=255, description="Email recovery"
    )
    email_2fa_key: Optional[str] = Field(None, description="Email 2FA key")
    platform_username: Optional[str] = Field(
        None, max_length=255, description="Platform username"
    )
    platform_password: Optional[str] = Field(
        None, max_length=255, description="Platform password"
    )
    ref_link: Optional[str] = Field(None, max_length=2048, description="Referral link")
    vps_proxy_info: Optional[str] = Field(None, description="VPS proxy information")
    digital_status: Optional[str] = Field(
        None, max_length=100, description="Digital status"
    )
    payment_method: Optional[str] = Field(None, description="Payment method")
    two_fa_key: Optional[str] = Field(None, description="Two-factor authentication key")
    kyc_status: Optional[str] = Field(None, max_length=50, description="KYC status")
    project_note: Optional[str] = Field(None, description="Project note")
    link_shared_date_to_staff: Optional[date] = Field(
        None, description="Link shared date to staff"
    )
    digital_note: Optional[str] = Field(None, description="Digital note")


class ProjectAccountCreate(ProjectAccountBase):
    """Schema for creating a new project account."""


class ProjectAccountUpdate(BaseModel):
    """Schema for updating an existing project account."""

    account_name: Optional[str] = Field(None, min_length=1, max_length=255)
    project_id: Optional[uuid.UUID] = None
    login_url: Optional[str] = Field(None, max_length=2048)
    project_staff_id: Optional[uuid.UUID] = None
    digital_staff_id: Optional[uuid.UUID] = None
    email_name: Optional[str] = Field(None, max_length=255)
    email_password: Optional[str] = Field(None, max_length=255)
    email_recovery: Optional[str] = Field(None, max_length=255)
    email_2fa_key: Optional[str] = None
    platform_username: Optional[str] = Field(None, max_length=255)
    platform_password: Optional[str] = Field(None, max_length=255)
    ref_link: Optional[str] = Field(None, max_length=2048)
    vps_proxy_info: Optional[str] = None
    digital_status: Optional[str] = Field(None, max_length=100)
    payment_method: Optional[str] = None
    two_fa_key: Optional[str] = None
    kyc_status: Optional[str] = Field(None, max_length=50)
    project_note: Optional[str] = None
    link_shared_date_to_staff: Optional[date] = None
    digital_note: Optional[str] = None


class ProjectAccountResponse(ProjectAccountBase):
    """Schema for project account responses."""

    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    created_by: Optional[uuid.UUID] = None
    updated_by: Optional[uuid.UUID] = None


# ===== Project Task Schemas =====
class ProjectTaskBase(BaseModel):
    """Base schema for Project Task data."""

    project_id: uuid.UUID = Field(..., description="Project ID")
    assigned_to_staff_id: Optional[uuid.UUID] = Field(
        None, description="Assigned to staff ID"
    )
    created_by_staff_id: Optional[uuid.UUID] = Field(
        None, description="Created by staff ID"
    )
    due_date: Optional[date] = Field(None, description="Due date")
    title: str = Field(..., min_length=1, max_length=255, description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    status: str = Field(default="open", max_length=50, description="Task status")


class ProjectTaskCreate(ProjectTaskBase):
    """Schema for creating a new project task."""


class ProjectTaskUpdate(BaseModel):
    """Schema for updating an existing project task."""

    project_id: Optional[uuid.UUID] = None
    assigned_to_staff_id: Optional[uuid.UUID] = None
    created_by_staff_id: Optional[uuid.UUID] = None
    due_date: Optional[date] = None
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[str] = Field(None, max_length=50)


class ProjectTaskResponse(ProjectTaskBase):
    """Schema for project task responses."""

    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    created_by: Optional[uuid.UUID] = None
    updated_by: Optional[uuid.UUID] = None


# ===== Filter Schemas =====
class ProjectFilters(BaseModel):
    """Schema for project filters."""

    status_project: Optional[str] = None
    status_data: Optional[str] = None
    project_staff_id: Optional[uuid.UUID] = None
    update_date: Optional[str] = None  # Format: YYYY-MM
    search_name: Optional[str] = None
    search_link: Optional[str] = None
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=10, ge=1, le=100)


# ===== Utility Schemas =====
class URLValidationResult(BaseModel):
    """Schema for URL validation result."""

    is_valid: bool
    status_code: Optional[int] = None
    error_message: Optional[str] = None
    response_time: Optional[float] = None


class ProjectDuplicateCheck(BaseModel):
    """Schema for project duplicate check result."""

    is_duplicate: bool
    duplicate_type: Optional[str] = None  # "name" or "link"
    existing_project_id: Optional[uuid.UUID] = None
    existing_project_name: Optional[str] = None
    message: str


class ProjectCreateResponse(BaseModel):
    """Schema for project creation response."""

    success: bool
    project: Optional[ProjectResponse] = None
    duplicate_check: Optional[ProjectDuplicateCheck] = None
    url_validation: Optional[URLValidationResult] = None
    message: str


class BulkDeleteRequest(BaseModel):
    """Schema for bulk delete request."""

    ids: List[uuid.UUID] = Field(..., description="List of project IDs to delete")


class BulkDeleteResponse(BaseModel):
    """Schema for bulk delete response."""

    results: List[Dict[str, Any]] = Field(
        ..., description="Results of delete operations"
    )


class DeleteProjectResponse(BaseModel):
    """Schema for single project delete response."""

    message: str = Field(..., description="Delete operation message")
    success: bool = Field(..., description="Whether delete was successful")


# ===== Export/Import Schemas =====
class ExportFieldMapping(BaseModel):
    """Schema for export field selection parameters."""

    project_staff_name: bool = Field(False, description="Include project staff name")
    start_date: bool = Field(False, description="Include project start date")
    update_date: bool = Field(False, description="Include project update date")
    commission_policy: bool = Field(False, description="Include commission policy")
    reward_policy: bool = Field(False, description="Include reward policy")
    other_policy: bool = Field(False, description="Include other policy")
    traffic_info: bool = Field(False, description="Include traffic information")
    withdrawal_status: bool = Field(False, description="Include withdrawal status")
    run_approval: bool = Field(False, description="Include run approval status")
    introduction: bool = Field(False, description="Include project introduction")
    evaluation_reason: bool = Field(False, description="Include evaluation reason")
    score_pre_run_check: bool = Field(False, description="Include pre-run check score")
    leader_note: bool = Field(False, description="Include leader notes")
    score_post_test_run_summary: bool = Field(
        False, description="Include post-test summary score"
    )
    run_level: bool = Field(False, description="Include run level score")
    stop_reason: bool = Field(False, description="Include stop reason")
    note: bool = Field(False, description="Include general notes")
    type_import_project: bool = Field(True, description="Include import project type")
    id_ai_extracted_project: bool = Field(
        False, description="Include AI extracted project ID"
    )


class ExportProjectsRequest(BaseModel):
    """Schema for export projects request parameters."""

    project_ids: Optional[str] = Field(
        None,
        description="Project IDs to export (comma-separated, e.g., '1,2,3'). If not provided, all projects will be exported.",
    )
    field_mapping: ExportFieldMapping = Field(default_factory=ExportFieldMapping)


class ExportProjectsResponse(BaseModel):
    """Schema for export projects response."""

    content: bytes
    headers: Dict[str, str]


class ImportExcelResponse(BaseModel):
    """Schema for import Excel response."""

    status: str = Field(..., description="Status of import operation")
    message: str = Field(..., description="Response message")
    session_id: str = Field(..., description="Session ID for tracking")
    total_rows: int = Field(..., description="Total number of rows processed")
    list_data: List[Dict[str, Any]] = Field(..., description="List of processed data")
    summary: Dict[str, int] = Field(..., description="Summary of import results")


class ImportVerifyRequest(BaseModel):
    """Schema for import verification request."""

    session_id: str = Field(..., description="Session ID from import-excel")


class ImportVerifyResponse(BaseModel):
    """Schema for import verification response."""

    success: bool = Field(..., description="Whether verification was successful")
    message: str = Field(..., description="Verification message")
    session_id: str = Field(..., description="Session ID")
    summary: Dict[str, int] = Field(..., description="Summary of verification results")
    data: List[Dict[str, Any]] = Field(..., description="Verified data")


class ImportBulkCreateRequest(BaseModel):
    """Schema for bulk create from session request."""

    session_id: str = Field(..., description="Session ID from import-verify")
    create_only_success: bool = Field(
        True, description="Only create projects with success status"
    )


class ImportBulkCreateResponse(BaseModel):
    """Schema for bulk create from session response."""

    success: bool = Field(..., description="Whether bulk creation was successful")
    message: str = Field(..., description="Bulk creation message")
    session_id: str = Field(..., description="Session ID")
    summary: Dict[str, int] = Field(..., description="Summary of creation results")
    results: List[Dict[str, Any]] = Field(..., description="Creation results")


# ===== Generic Response Schemas =====
class APIResponse(BaseModel):
    """Generic API response wrapper."""

    success: bool = Field(..., description="Whether the operation was successful")
    message: str = Field(..., description="Response message")
    data: Optional[Dict[str, Any]] = Field(None, description="Response data")
    timestamp: datetime = Field(
        default_factory=datetime.now, description="Response timestamp"
    )


class PaginatedAPIResponse(BaseModel):
    """Generic paginated API response wrapper."""

    success: bool = Field(..., description="Whether the operation was successful")
    message: str = Field(..., description="Response message")
    data: Optional[Dict[str, Any]] = Field(None, description="Response data")
    pagination: Optional[Dict[str, Any]] = Field(
        None, description="Pagination information"
    )
    timestamp: datetime = Field(
        default_factory=datetime.now, description="Response timestamp"
    )
