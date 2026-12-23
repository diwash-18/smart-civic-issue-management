from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base
from app.models.base import MYSQL_TABLE_ARGS, PK_BIGINT, sql_enum_values, utc_now
from app.models.enums import CommentVisibility, PriorityLevel, ReportStatus

if TYPE_CHECKING:
    from app.models.analytics import ModelPredictionLog, ReportDuplicate
    from app.models.master_data import Department, IssueCategory, Ward
    from app.models.user import User


class CivicReport(Base):
    """Main civic issue report record (authenticated reporters only; DEC-05)."""

    __tablename__ = "civic_reports"
    __table_args__ = (
        CheckConstraint(
            f"status IN ({sql_enum_values(ReportStatus)})",
            name="ck_civic_reports_status_valid",
        ),
        CheckConstraint(
            f"official_priority IS NULL OR official_priority IN ({sql_enum_values(PriorityLevel)})",
            name="ck_civic_reports_official_priority_valid",
        ),
        CheckConstraint(
            f"model_priority IS NULL OR model_priority IN ({sql_enum_values(PriorityLevel)})",
            name="ck_civic_reports_model_priority_valid",
        ),
        CheckConstraint(
            "latitude IS NULL OR (latitude >= -90 AND latitude <= 90)",
            name="ck_civic_reports_latitude_range",
        ),
        CheckConstraint(
            "longitude IS NULL OR (longitude >= -180 AND longitude <= 180)",
            name="ck_civic_reports_longitude_range",
        ),
        Index("ix_civic_reports_status_created", "status", "created_at"),
        Index("ix_civic_reports_ward_category", "ward_id", "category_id"),
        Index("ix_civic_reports_category_created", "category_id", "created_at"),
        Index("ix_civic_reports_reporter_id", "reporter_id"),
        Index("ix_civic_reports_synthetic_status", "is_synthetic", "status"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(PK_BIGINT, primary_key=True, autoincrement=True)
    # Non-guessable human-readable tracking code (DEC-04).
    reference_code: Mapped[str] = mapped_column(
        String(32), nullable=False, unique=True
    )
    reporter_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    category_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("issue_categories.id", ondelete="RESTRICT"),
        nullable=False,
    )
    ward_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("wards.id", ondelete="RESTRICT"),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    location_text: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    latitude: Mapped[Optional[Decimal]] = mapped_column(Numeric(9, 6), nullable=True)
    longitude: Mapped[Optional[Decimal]] = mapped_column(Numeric(9, 6), nullable=True)
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=ReportStatus.SUBMITTED.value,
    )
    official_priority: Mapped[Optional[str]] = mapped_column(
        String(15), nullable=True
    )
    model_priority: Mapped[Optional[str]] = mapped_column(String(15), nullable=True)
    is_synthetic: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now, onupdate=utc_now
    )
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    reporter: Mapped[User] = relationship(
        "User",
        back_populates="submitted_reports",
        foreign_keys=[reporter_id],
    )
    category: Mapped[IssueCategory] = relationship(
        "IssueCategory", back_populates="reports"
    )
    ward: Mapped[Ward] = relationship("Ward", back_populates="reports")
    attachments: Mapped[list[ReportAttachment]] = relationship(
        "ReportAttachment",
        back_populates="report",
        cascade="all, delete-orphan",
    )
    assignments: Mapped[list[ReportAssignment]] = relationship(
        "ReportAssignment", back_populates="report"
    )
    status_history: Mapped[list[ReportStatusHistory]] = relationship(
        "ReportStatusHistory", back_populates="report"
    )
    comments: Mapped[list[IssueComment]] = relationship(
        "IssueComment", back_populates="report"
    )
    duplicate_links_as_source: Mapped[list[ReportDuplicate]] = relationship(
        "ReportDuplicate",
        back_populates="report",
        foreign_keys="ReportDuplicate.report_id",
    )
    duplicate_links_as_candidate: Mapped[list[ReportDuplicate]] = relationship(
        "ReportDuplicate",
        back_populates="candidate_report",
        foreign_keys="ReportDuplicate.candidate_report_id",
    )
    prediction_logs: Mapped[list[ModelPredictionLog]] = relationship(
        "ModelPredictionLog", back_populates="report"
    )


class ReportAttachment(Base):
    """Metadata for uploaded evidence files (bytes stored outside the database)."""

    __tablename__ = "report_attachments"
    __table_args__ = (
        CheckConstraint("file_size > 0", name="ck_report_attachments_size_positive"),
        Index("ix_report_attachments_report_id", "report_id"),
        Index("ix_report_attachments_uploaded_by", "uploaded_by"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(PK_BIGINT, primary_key=True, autoincrement=True)
    report_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("civic_reports.id", ondelete="CASCADE"),
        nullable=False,
    )
    uploaded_by: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    storage_key: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now
    )

    report: Mapped[CivicReport] = relationship(
        "CivicReport", back_populates="attachments"
    )
    uploader: Mapped[User] = relationship(
        "User", back_populates="uploaded_attachments"
    )


class ReportAssignment(Base):
    """Preserved history of department/officer assignments for civic reports."""

    __tablename__ = "report_assignments"
    __table_args__ = (
        Index("ix_report_assignments_report_id", "report_id"),
        Index("ix_report_assignments_department_id", "department_id"),
        Index("ix_report_assignments_assigned_by", "assigned_by"),
        Index("ix_report_assignments_officer_active", "officer_id", "ended_at"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(PK_BIGINT, primary_key=True, autoincrement=True)
    report_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("civic_reports.id", ondelete="RESTRICT"),
        nullable=False,
    )
    department_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("departments.id", ondelete="RESTRICT"),
        nullable=False,
    )
    officer_id: Mapped[Optional[int]] = mapped_column(
        PK_BIGINT,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=True,
    )
    assigned_by: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    assignment_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now
    )
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    report: Mapped[CivicReport] = relationship(
        "CivicReport", back_populates="assignments"
    )
    department: Mapped[Department] = relationship(
        "Department", back_populates="assignments"
    )
    officer: Mapped[Optional[User]] = relationship(
        "User",
        back_populates="assigned_reports",
        foreign_keys=[officer_id],
    )
    assigner: Mapped[User] = relationship(
        "User",
        back_populates="assignments_made",
        foreign_keys=[assigned_by],
    )


class ReportStatusHistory(Base):
    """Append-only timeline recording every status change on a civic report."""

    __tablename__ = "report_status_history"
    __table_args__ = (
        CheckConstraint(
            f"old_status IS NULL OR old_status IN ({sql_enum_values(ReportStatus)})",
            name="ck_report_status_history_old_valid",
        ),
        CheckConstraint(
            f"new_status IN ({sql_enum_values(ReportStatus)})",
            name="ck_report_status_history_new_valid",
        ),
        Index("ix_report_status_history_report_changed", "report_id", "changed_at"),
        Index("ix_report_status_history_changed_by", "changed_by"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(PK_BIGINT, primary_key=True, autoincrement=True)
    report_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("civic_reports.id", ondelete="RESTRICT"),
        nullable=False,
    )
    changed_by: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    old_status: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    new_status: Mapped[str] = mapped_column(String(30), nullable=False)
    public_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    internal_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    changed_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now
    )

    report: Mapped[CivicReport] = relationship(
        "CivicReport", back_populates="status_history"
    )
    actor: Mapped[User] = relationship("User", back_populates="status_changes")


class IssueComment(Base):
    """Public clarifications and internal staff-only notes for a report."""

    __tablename__ = "issue_comments"
    __table_args__ = (
        CheckConstraint(
            f"visibility IN ({sql_enum_values(CommentVisibility)})",
            name="ck_issue_comments_visibility_valid",
        ),
        Index(
            "ix_issue_comments_report_visibility",
            "report_id",
            "visibility",
            "created_at",
        ),
        Index("ix_issue_comments_author_id", "author_id"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(PK_BIGINT, primary_key=True, autoincrement=True)
    report_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("civic_reports.id", ondelete="RESTRICT"),
        nullable=False,
    )
    author_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    body: Mapped[str] = mapped_column(Text, nullable=False)
    visibility: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now
    )

    report: Mapped[CivicReport] = relationship(
        "CivicReport", back_populates="comments"
    )
    author: Mapped[User] = relationship("User", back_populates="comments")
