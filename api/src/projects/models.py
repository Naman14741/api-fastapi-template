import uuid
from datetime import UTC, datetime

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.types import DECIMAL

from ...core.database import Base


class Project(Base):
    __tablename__ = "tbl_projects"

    id = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4)
    name = Column(String(255), unique=True, nullable=False, index=True)
    url = Column(String(2048), index=True)
    project_staff_id = Column(UUID(as_uuid=True), nullable=True)
    start_date = Column(
        DateTime(timezone=True), index=True, nullable=False, default=datetime.now(UTC)
    )
    update_date = Column(
        DateTime(timezone=True), index=True, nullable=True, onupdate=datetime.now(UTC)
    )
    status_project = Column(String(100), index=True)
    status_data = Column(String(100), index=True)
    introduction = Column(Text)
    commission_policy = Column(Text)
    reward_policy = Column(Text)
    other_policy = Column(Text)
    withdrawal_status = Column(String(100), index=True)
    traffic_info = Column(Text)
    evaluation_reason = Column(Text)
    score_pre_run_check = Column(Text)
    run_approval = Column(String(50), index=True)
    leader_note = Column(Text)
    score_post_test_run_summary = Column(Text)
    run_level = Column(DECIMAL(3, 1))
    stop_reason = Column(Text)
    type_import_project = Column(String(255), index=True)
    id_ai_extracted_project = Column(String(255))
    note = Column(Text)

    # Heavy relationships - use noload by default
    accounts = relationship("ProjectAccount", back_populates="project", lazy="noload")
    tasks = relationship("ProjectTask", back_populates="project", lazy="noload")
    history = relationship(
        "ProjectHistory",
        back_populates="project",
        lazy="noload",
        cascade="all, delete-orphan",
    )

    # Composite indexes for common query patterns
    __table_args__ = (
        Index("idx_project_status_staff", "status_project", "project_staff_id"),
        Index("idx_project_update_date_status", "update_date", "status_project"),
    )


class ProjectAccount(Base):
    __tablename__ = "tbl_project_accounts"

    id = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4)
    project_id = Column(
        UUID(as_uuid=True), ForeignKey("tbl_projects.id"), nullable=False
    )
    account_name = Column(String(255), nullable=False)
    login_url = Column(String(2048))
    project_staff_id = Column(UUID(as_uuid=True), nullable=True)
    digital_staff_id = Column(UUID(as_uuid=True), nullable=True)
    email_name = Column(String(255))
    email_password = Column(String(255))
    email_recovery = Column(String(255))
    email_2fa_key = Column(Text)
    platform_username = Column(String(255))
    platform_password = Column(String(255))
    ref_link = Column(String(2048))
    vps_proxy_info = Column(Text)
    digital_status = Column(String(100))
    payment_method = Column(Text)
    two_fa_key = Column(Text)
    kyc_status = Column(String(50))
    project_note = Column(Text)
    link_shared_date_to_staff = Column(DateTime(timezone=True), nullable=True)
    digital_note = Column(Text)

    __table_args__ = (UniqueConstraint("project_id", "account_name"),)

    # Relationships - Optimized lazy loading
    project = relationship("Project", back_populates="accounts", lazy="select")
    ads_reports = relationship(
        "AdsReport", back_populates="project_account", lazy="noload"
    )
    withdrawal_plans = relationship(
        "WithdrawalPlan", back_populates="project_account", lazy="noload"
    )


class ProjectTask(Base):
    __tablename__ = "tbl_project_tasks"

    id = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4)
    project_id = Column(
        UUID(as_uuid=True), ForeignKey("tbl_projects.id"), nullable=False
    )
    assigned_to_staff_id = Column(UUID(as_uuid=True), nullable=True)
    created_by_staff_id = Column(UUID(as_uuid=True), nullable=True)
    created_at = Column(
        DateTime(timezone=True), default=datetime.now(UTC), nullable=False
    )
    due_date = Column(DateTime(timezone=True), nullable=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(String(50), nullable=False, default="open")

    # Relationships - Optimized lazy loading
    project = relationship("Project", back_populates="tasks", lazy="select")


class ProjectHistory(Base):
    __tablename__ = "tbl_project_history"

    history_id = Column(
        UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4
    )
    project_id = Column(
        UUID(as_uuid=True), ForeignKey("tbl_projects.id", ondelete="CASCADE")
    )
    name = Column(String(255))
    url = Column(String(2048))
    project_staff_id = Column(UUID(as_uuid=True), nullable=True)
    start_date = Column(DateTime(timezone=True), nullable=True)
    update_date = Column(DateTime(timezone=True), nullable=True)
    status_project = Column(String(100))
    status_data = Column(String(100))
    introduction = Column(Text)
    commission_policy = Column(Text)
    reward_policy = Column(Text)
    other_policy = Column(Text)
    withdrawal_status = Column(String(100))
    traffic_info = Column(Text)

    evaluation_reason = Column(Text)
    score_pre_run_check = Column(Text)
    run_approval = Column(String(50))
    leader_note = Column(Text)
    score_post_test_run_summary = Column(Text)
    run_level = Column(DECIMAL(3, 1))
    stop_reason = Column(Text)
    type_import_project = Column(String(255))
    id_ai_extracted_project = Column(String(255))
    note = Column(Text)
    history_action = Column(String(10), nullable=False)
    history_timestamp = Column(
        DateTime(timezone=True), default=datetime.now(UTC), nullable=False
    )

    project = relationship("Project", back_populates="history", lazy="select")


class AdsReport(Base):
    __tablename__ = "tbl_ads_reports"

    id = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4)
    report_date = Column(DateTime(timezone=True), nullable=False)
    project_staff_id = Column(UUID(as_uuid=True), nullable=False)
    project_account_id = Column(
        UUID(as_uuid=True), ForeignKey("tbl_project_accounts.id"), nullable=False
    )
    action_type = Column(String(100))  # Hành động
    sales_amount = Column(DECIMAL(15, 2))  # DOANH SỐ
    ref_code = Column(String(100))  # Ref
    withdrawal_info = Column(Text)  # Rút tiền
    monthly_sales = Column(DECIMAL(15, 2))  # DOANH SỐ CỦA THÁNG
    sales_channel = Column(String(100))  # Bán
    receiving_wallet = Column(String(255))  # Ví nhận tiền
    transaction_history = Column(Text)  # Lịch sử giao dịch
    transaction_image_url = Column(String(2048))  # Ảnh Giao Dịch
    note = Column(Text)  # Note project

    # Relationships - Optimized lazy loading
    project_account = relationship(
        "ProjectAccount", back_populates="ads_reports", lazy="select"
    )


class WithdrawalPlan(Base):
    __tablename__ = "tbl_withdrawal_plans"

    id = Column(UUID(as_uuid=True), primary_key=True, index=True, default=uuid.uuid4)
    project_account_id = Column(
        UUID(as_uuid=True), ForeignKey("tbl_project_accounts.id"), nullable=False
    )
    created_by_staff_id = Column(UUID(as_uuid=True), nullable=False)
    request_date = Column(DateTime(timezone=True), nullable=True)  # NGÀY YÊU Cầu
    expected_date = Column(DateTime(timezone=True), nullable=True)  # NGÀY DỰ KIẾN
    amount = Column(DECIMAL(15, 2), nullable=False)
    status = Column(
        String(50), nullable=False, default="pending"
    )  # 'pending', 'approved', 'completed', 'rejected'
    note = Column(Text)  # NOTE

    # Relationships - Optimized lazy loading
    project_account = relationship(
        "ProjectAccount", back_populates="withdrawal_plans", lazy="select"
    )
