import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field

from api.src.keywords.models import KeywordStatus, KeywordStatusRun


# ===== Pagination Schemas =====
class PaginatedResponse(BaseModel):
    """Base schema for paginated responses."""

    items: list[Any]
    total_items: int
    page: int
    limit: int
    total_pages: int


# ===== Domain Schemas =====
class DomainBase(BaseModel):
    """Base schema for Domain data."""

    name: str = Field(..., min_length=1, max_length=255, description="Domain name")


class DomainCreate(DomainBase):
    """Schema for creating a new domain."""


class DomainUpdate(BaseModel):
    """Schema for updating an existing domain."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)


class DomainResponse(DomainBase):
    """Schema for domain responses."""

    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    created_by: Optional[uuid.UUID] = None
    updated_by: Optional[uuid.UUID] = None


class DomainInfo(BaseModel):
    """Schema for domain information in keyword responses."""

    model_config = ConfigDict(from_attributes=True)
    name: str
    id: uuid.UUID


# ===== Niche Schemas =====
class NicheBase(BaseModel):
    """Base schema for Niche data."""

    name: str = Field(..., min_length=1, max_length=255, description="Niche name")
    domain_id: uuid.UUID = Field(..., description="Domain ID")


class NicheCreate(NicheBase):
    """Schema for creating a new niche."""


class NicheUpdate(BaseModel):
    """Schema for updating an existing niche."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    domain_id: Optional[uuid.UUID] = None


class NicheResponse(NicheBase):
    """Schema for niche responses."""

    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    created_by: Optional[uuid.UUID] = None
    updated_by: Optional[uuid.UUID] = None


class NicheInfo(BaseModel):
    """Schema for niche information in keyword responses."""

    model_config = ConfigDict(from_attributes=True)
    name: str
    domain_id: uuid.UUID
    id: uuid.UUID


# ===== Subniche Schemas =====
class SubnicheBase(BaseModel):
    """Base schema for Subniche data."""

    name: str = Field(..., min_length=1, max_length=255, description="Subniche name")
    niche_id: uuid.UUID = Field(..., description="Niche ID")


class SubnicheCreate(SubnicheBase):
    """Schema for creating a new subniche."""


class SubnicheUpdate(BaseModel):
    """Schema for updating an existing subniche."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    niche_id: Optional[uuid.UUID] = None


class SubnicheResponse(SubnicheBase):
    """Schema for subniche responses."""

    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    created_by: Optional[uuid.UUID] = None
    updated_by: Optional[uuid.UUID] = None


class SubnicheInfo(BaseModel):
    """Schema for subniche information in keyword responses."""

    model_config = ConfigDict(from_attributes=True)
    name: str
    id: uuid.UUID
    niche_id: uuid.UUID


# ===== Keyword Schemas =====
class KeywordBase(BaseModel):
    """Base schema for Keyword data."""

    prefix: Optional[str] = Field(None, max_length=255, description="Keyword prefix")
    main_keyword: str = Field(
        ..., min_length=1, max_length=255, description="Main keyword"
    )
    suffix: Optional[str] = Field(None, max_length=255, description="Keyword suffix")
    full_keyword: str = Field(
        ..., min_length=1, max_length=1024, description="Full keyword"
    )
    scan_platform: Optional[list[str]] = Field(None, description="Scan platform")
    total_links_scanned: int = Field(default=0, ge=0, description="Total links scanned")
    total_links_new: int = Field(default=0, ge=0, description="Total new links")
    total_links_dupicate: int = Field(
        default=0, ge=0, description="Total duplicate links"
    )
    status: KeywordStatus = Field(
        default=KeywordStatus.ACTIVE, description="Keyword status"
    )
    status_run: KeywordStatusRun = Field(
        default=KeywordStatusRun.NOTSTARTED, description="Run status"
    )
    favorite: bool = Field(default=False, description="Is favorite")
    scheduler_config: Optional[dict[str, Any]] = Field(
        None, description="Scheduler configuration"
    )
    domain_id: uuid.UUID = Field(..., description="Domain ID")
    niche_id: uuid.UUID = Field(..., description="Niche ID")
    list_sub_niche_id: Optional[list[uuid.UUID]] = Field(
        None, description="List of Subniche IDs"
    )
    project_staff_id: Optional[uuid.UUID] = Field(None, description="Project staff ID")


class KeywordCreate(BaseModel):
    """Schema for creating a new keyword."""

    prefix: Optional[str] = Field(None, max_length=255, description="Keyword prefix")
    main_keyword: str = Field(
        ..., min_length=1, max_length=255, description="Main keyword"
    )
    suffix: Optional[str] = Field(None, max_length=255, description="Keyword suffix")
    domain_id: uuid.UUID = Field(..., description="Domain ID")
    niche_id: uuid.UUID = Field(..., description="Niche ID")
    list_sub_niche_id: Optional[list[uuid.UUID]] = Field(
        None, description="List of Subniche IDs"
    )


class KeywordUpdate(BaseModel):
    """Schema for updating an existing keyword."""

    scan_platform: Optional[list[str]] = Field(None)
    status: Optional[KeywordStatus] = None
    status_run: Optional[KeywordStatusRun] = None
    favorite: Optional[bool] = None
    scheduler_config: Optional[dict[str, Any]] = None
    project_staff_id: Optional[uuid.UUID] = None
    list_sub_niche_id: Optional[list[uuid.UUID]] = Field(
        None, description="List of Subniche IDs"
    )


class KeywordResponse(KeywordBase):
    """Schema for keyword responses."""

    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    created_by: Optional[uuid.UUID] = None
    updated_by: Optional[uuid.UUID] = None


class KeywordResponseWithRelations(KeywordResponse):
    """Schema for keyword responses with domain, niche, and subniche information."""

    domain: Optional[DomainInfo] = None
    niche: Optional[NicheInfo] = None
    list_sub_niche: Optional[list[SubnicheInfo]] = None


class PaginatedKeywordResponse(PaginatedResponse):
    """Schema for paginated keyword responses."""

    items: list[KeywordResponseWithRelations]


# ===== Keyword History Search Schemas =====
class KeywordHistorySearchBase(BaseModel):
    """Base schema for Keyword History Search data."""

    search_results: dict[str, Any] = Field(..., description="Search results")
    total_link_search: int = Field(default=0, ge=0, description="Total links searched")
    total_link_search_new: int = Field(default=0, ge=0, description="Total new links")
    total_link_search_dup: int = Field(
        default=0, ge=0, description="Total duplicate links"
    )
    keyword_id: uuid.UUID = Field(..., description="Keyword ID")
    project_staff_id: Optional[uuid.UUID] = Field(None, description="Project staff ID")


class KeywordHistorySearchCreate(KeywordHistorySearchBase):
    """Schema for creating a new keyword history search."""


class KeywordHistorySearchUpdate(BaseModel):
    """Schema for updating an existing keyword history search."""

    search_results: Optional[dict[str, Any]] = None
    total_link_search: Optional[int] = Field(None, ge=0)
    total_link_search_new: Optional[int] = Field(None, ge=0)
    total_link_search_dup: Optional[int] = Field(None, ge=0)
    keyword_id: Optional[uuid.UUID] = None
    project_staff_id: Optional[uuid.UUID] = None


class KeywordHistorySearchResponse(KeywordHistorySearchBase):
    """Schema for keyword history search responses."""

    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    search_date: datetime


# ===== Keyword History Schemas =====
class KeywordHistoryBase(BaseModel):
    """Base schema for Keyword History data."""

    history_action: str = Field(..., max_length=50, description="History action")
    keyword_id: uuid.UUID = Field(..., description="Keyword ID")
    prefix: Optional[str] = Field(None, max_length=255)
    main_keyword: str = Field(..., min_length=1, max_length=255)
    suffix: Optional[str] = Field(None, max_length=255)
    scan_platform: Optional[list[str]] = Field(None)
    total_links_scanned: Optional[int] = Field(None, ge=0)
    status: Optional[KeywordStatus] = None
    favorite: Optional[bool] = None
    scheduler_config: Optional[dict[str, Any]] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    domain_id: uuid.UUID = Field(..., description="Domain ID")
    niche_id: uuid.UUID = Field(..., description="Niche ID")
    list_sub_niche_id: Optional[list[uuid.UUID]] = Field(
        None, description="List of Subniche IDs"
    )
    project_staff_id: Optional[uuid.UUID] = Field(None, description="Project staff ID")


class KeywordHistoryCreate(KeywordHistoryBase):
    """Schema for creating a new keyword history."""


class KeywordHistoryUpdate(BaseModel):
    """Schema for updating an existing keyword history."""

    history_action: Optional[str] = Field(None, max_length=50)
    keyword_id: Optional[uuid.UUID] = None
    prefix: Optional[str] = Field(None, max_length=255)
    main_keyword: Optional[str] = Field(None, min_length=1, max_length=255)
    suffix: Optional[str] = Field(None, max_length=255)
    scan_platform: Optional[list[str]] = Field(None)
    total_links_scanned: Optional[int] = Field(None, ge=0)
    status: Optional[KeywordStatus] = None
    favorite: Optional[bool] = None
    scheduler_config: Optional[dict[str, Any]] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    domain_id: Optional[uuid.UUID] = None
    niche_id: Optional[uuid.UUID] = None
    list_sub_niche_id: Optional[list[uuid.UUID]] = None
    project_staff_id: Optional[uuid.UUID] = None


class KeywordHistoryResponse(KeywordHistoryBase):
    """Schema for keyword history responses."""

    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    history_timestamp: datetime
