from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base
from app.models.base import MYSQL_TABLE_ARGS, PK_BIGINT, utc_now

if TYPE_CHECKING:
    from app.models.analytics import AuditLog, ReportDuplicate
    from app.models.master_data import Department, Ward
    from app.models.report import (
        CivicReport,
        IssueComment,
        ReportAssignment,
        ReportAttachment,
        ReportStatusHistory,
    )
    from app.models.role import Role


class User(Base):
    """Single user model covering CITIZEN, OFFICER, and ADMIN accounts."""

    __tablename__ = "users"
    __table_args__ = (
        Index("ix_users_role_id", "role_id"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(PK_BIGINT, primary_key=True, autoincrement=True)
    role_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("roles.id", ondelete="RESTRICT"),
        nullable=False,
    )
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(190), nullable=False, unique=True)
    phone: Mapped[Optional[str]] = mapped_column(String(25), nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_synthetic: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now, onupdate=utc_now
    )

    role: Mapped[Role] = relationship("Role", back_populates="users")
    officer_ward_links: Mapped[list[OfficerWard]] = relationship(
        "OfficerWard",
        back_populates="officer",
        cascade="all, delete-orphan",
    )
    officer_department_links: Mapped[list[OfficerDepartment]] = relationship(
        "OfficerDepartment",
        back_populates="officer",
        cascade="all, delete-orphan",
    )
    submitted_reports: Mapped[list[CivicReport]] = relationship(
        "CivicReport",
        back_populates="reporter",
        foreign_keys="CivicReport.reporter_id",
    )
    uploaded_attachments: Mapped[list[ReportAttachment]] = relationship(
        "ReportAttachment",
        back_populates="uploader",
    )
    assigned_reports: Mapped[list[ReportAssignment]] = relationship(
        "ReportAssignment",
        back_populates="officer",
        foreign_keys="ReportAssignment.officer_id",
    )
    assignments_made: Mapped[list[ReportAssignment]] = relationship(
        "ReportAssignment",
        back_populates="assigner",
        foreign_keys="ReportAssignment.assigned_by",
    )
    status_changes: Mapped[list[ReportStatusHistory]] = relationship(
        "ReportStatusHistory",
        back_populates="actor",
    )
    comments: Mapped[list[IssueComment]] = relationship(
        "IssueComment",
        back_populates="author",
    )
    duplicate_reviews: Mapped[list[ReportDuplicate]] = relationship(
        "ReportDuplicate",
        back_populates="reviewer",
    )
    audit_logs: Mapped[list[AuditLog]] = relationship(
        "AuditLog",
        back_populates="actor",
    )


class OfficerWard(Base):
    """Many-to-many scoping table assigning officers to authorized wards (DEC-08)."""

    __tablename__ = "officer_wards"
    __table_args__ = (
        Index("ix_officer_wards_ward_id", "ward_id"),
        MYSQL_TABLE_ARGS,
    )

    user_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    ward_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("wards.id", ondelete="RESTRICT"),
        primary_key=True,
    )
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now
    )

    officer: Mapped[User] = relationship("User", back_populates="officer_ward_links")
    ward: Mapped[Ward] = relationship("Ward", back_populates="officer_links")


class OfficerDepartment(Base):
    """Many-to-many scoping table assigning officers to departments (DEC-08)."""

    __tablename__ = "officer_departments"
    __table_args__ = (
        Index("ix_officer_departments_department_id", "department_id"),
        MYSQL_TABLE_ARGS,
    )

    user_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    department_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("departments.id", ondelete="RESTRICT"),
        primary_key=True,
    )
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now
    )

    officer: Mapped[User] = relationship(
        "User", back_populates="officer_department_links"
    )
    department: Mapped[Department] = relationship(
        "Department", back_populates="officer_links"
    )
