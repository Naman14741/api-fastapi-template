import uuid
from datetime import UTC, datetime
from enum import Enum

from sqlalchemy import ARRAY, JSON, Boolean, Column, DateTime
from sqlalchemy import Enum as SQLEnum
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from api.core.database import Base


class KeywordStatus(str, Enum):
    """Enum for keyword status."""

    ACTIVE = "active"
    DEACTIVATED = "deactivated"


class KeywordStatusRun(str, Enum):
    """Enum for keyword run status."""

    RUNNING = "running"
    ERROR = "error"
    SUCCESS = "success"
    NOTSTARTED = "not-started"


class Domain(Base):
    """Domain model for database."""

    __tablename__ = "tbl_domains"

    id = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4)
    name = Column(String(255), unique=True, nullable=False)
    created_at = Column(
        DateTime(timezone=True), nullable=True, default=datetime.now(UTC)
    )
    updated_at = Column(
        DateTime(timezone=True), nullable=True, onupdate=datetime.now(UTC)
    )
    created_by = Column(UUID(as_uuid=True), nullable=True)
    updated_by = Column(UUID(as_uuid=True), nullable=True)

    # Relationships
    niches = relationship("Niche", back_populates="domain")
    keywords = relationship("Keyword", back_populates="domain")


class Niche(Base):
    """Niche model for database."""

    __tablename__ = "tbl_niches"

    id = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4)
    name = Column(String(255), unique=False, nullable=False)
    domain_id = Column(UUID(as_uuid=True), ForeignKey("tbl_domains.id"), nullable=False)
    created_at = Column(
        DateTime(timezone=True), nullable=True, default=datetime.now(UTC)
    )
    updated_at = Column(
        DateTime(timezone=True), nullable=True, onupdate=datetime.now(UTC)
    )
    created_by = Column(UUID(as_uuid=True), nullable=True)
    updated_by = Column(UUID(as_uuid=True), nullable=True)

    # Relationships
    domain = relationship("Domain", back_populates="niches")
    subniches = relationship("Subniche", back_populates="niche")
    keywords = relationship("Keyword", back_populates="niche")


class Subniche(Base):
    """Subniche model for database."""

    __tablename__ = "tbl_subniches"

    id = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4)
    name = Column(String(255), unique=False, nullable=False)
    niche_id = Column(UUID(as_uuid=True), ForeignKey("tbl_niches.id"), nullable=False)
    created_at = Column(
        DateTime(timezone=True), nullable=True, default=datetime.now(UTC)
    )
    updated_at = Column(
        DateTime(timezone=True), nullable=True, onupdate=datetime.now(UTC)
    )
    created_by = Column(UUID(as_uuid=True), nullable=True)
    updated_by = Column(UUID(as_uuid=True), nullable=True)

    # Relationships
    niche = relationship("Niche", back_populates="subniches")
    # Removed direct relationship to keywords since keywords now have multiple subniches


class Keyword(Base):
    """Keyword model for database."""

    __tablename__ = "tbl_keywords"

    id = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4)
    prefix = Column(String(255), nullable=True)
    main_keyword = Column(String(255), nullable=False)
    suffix = Column(String(255), nullable=True)
    full_keyword = Column(String(1024), unique=True, nullable=False)
    scan_platform = Column(
        ARRAY(String(100)), nullable=False, default=["website", "youtube"]
    )
    total_links_scanned = Column(Integer, default=0, nullable=False)
    total_links_new = Column(Integer, default=0, nullable=False)
    total_links_dupicate = Column(Integer, default=0, nullable=False)
    status = Column(
        SQLEnum(KeywordStatus), nullable=False, default=KeywordStatus.ACTIVE
    )
    status_run = Column(
        SQLEnum(KeywordStatusRun), nullable=False, default=KeywordStatusRun.NOTSTARTED
    )
    favorite = Column(Boolean, nullable=False, default=False)
    scheduler_config = Column(JSON, nullable=True)
    created_at = Column(
        DateTime(timezone=True), nullable=False, default=datetime.now(UTC)
    )
    updated_at = Column(
        DateTime(timezone=True), nullable=True, onupdate=datetime.now(UTC)
    )
    created_by = Column(UUID(as_uuid=True), nullable=False)
    updated_by = Column(UUID(as_uuid=True), nullable=True)
    domain_id = Column(UUID(as_uuid=True), ForeignKey("tbl_domains.id"), nullable=False)
    niche_id = Column(UUID(as_uuid=True), ForeignKey("tbl_niches.id"), nullable=False)
    list_sub_niche_id = Column(ARRAY(UUID(as_uuid=True)), nullable=False, default=list)
    project_staff_id = Column(UUID(as_uuid=True), nullable=True)

    # Relationships
    domain = relationship("Domain", back_populates="keywords")
    niche = relationship("Niche", back_populates="keywords")
    # Removed direct subniche relationship since keywords now have multiple subniches


class KeywordHistorySearch(Base):
    """Keyword history search model for database."""

    __tablename__ = "tbl_keyword_history_search"

    id = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4)
    search_results = Column(JSON, nullable=False)
    search_date = Column(
        DateTime(timezone=True), nullable=False, default=datetime.now(UTC)
    )
    total_link_search = Column(Integer, default=0, nullable=False)
    total_link_search_new = Column(Integer, default=0, nullable=False)
    total_link_search_dup = Column(Integer, default=0, nullable=False)
    keyword_id = Column(
        UUID(as_uuid=True), nullable=False
    )  # Removed ForeignKey constraint
    project_staff_id = Column(UUID(as_uuid=True), nullable=True)

    # Removed relationship to allow keyword deletion without affecting history


class KeywordHistory(Base):
    """Keyword history model for database."""

    __tablename__ = "tbl_keyword_histories"

    id = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4)
    history_action = Column(
        String(50), nullable=False
    )  # e.g., INSERT, UPDATE, DEACTIVATE
    history_timestamp = Column(
        DateTime(timezone=True), nullable=False, default=datetime.now(UTC)
    )

    # Snapshot of tbl_keywords data
    keyword_id = Column(
        UUID(as_uuid=True), nullable=False
    )  # Removed ForeignKey constraint
    prefix = Column(String(255), nullable=True)
    main_keyword = Column(String(255), nullable=False)
    suffix = Column(String(255), nullable=True)
    scan_platform = Column(ARRAY(String(100)), nullable=False)
    total_links_scanned = Column(Integer, nullable=True)
    status = Column(SQLEnum(KeywordStatus), nullable=True)
    favorite = Column(Boolean, nullable=True)
    scheduler_config = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(DateTime(timezone=True), nullable=True)
    created_by = Column(UUID(as_uuid=True), nullable=True)
    updated_by = Column(UUID(as_uuid=True), nullable=True)
    domain_id = Column(UUID(as_uuid=True), nullable=False)
    niche_id = Column(UUID(as_uuid=True), nullable=False)
    list_sub_niche_id = Column(ARRAY(UUID(as_uuid=True)), nullable=True)
    project_staff_id = Column(UUID(as_uuid=True), nullable=True)

    # Removed relationship to allow keyword deletion without affecting history
