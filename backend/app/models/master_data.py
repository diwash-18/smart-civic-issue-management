from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any, Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base
from app.models.base import MYSQL_TABLE_ARGS, PK_BIGINT, utc_now

if TYPE_CHECKING:
    from app.models.report import CivicReport, ReportAssignment
    from app.models.user import OfficerDepartment, OfficerWard


class Ward(Base):
    """Official municipal wards (database-driven; supports all official wards)."""

    __tablename__ = "wards"
    __table_args__ = (
        UniqueConstraint(
            "municipality_name",
            "ward_number",
            name="uq_wards_municipality_number",
        ),
        CheckConstraint("ward_number >= 1", name="ck_wards_number_positive"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(PK_BIGINT, primary_key=True, autoincrement=True)
    municipality_name: Mapped[str] = mapped_column(String(150), nullable=False)
    ward_number: Mapped[int] = mapped_column(Integer, nullable=False)
    name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    boundary_geojson: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSON, nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now, onupdate=utc_now
    )

    reports: Mapped[list[CivicReport]] = relationship(
        "CivicReport", back_populates="ward"
    )
    officer_links: Mapped[list[OfficerWard]] = relationship(
        "OfficerWard", back_populates="ward"
    )


class Department(Base):
    """Municipal departments responsible for civic issues (verified before seeding)."""

    __tablename__ = "departments"
    __table_args__ = (MYSQL_TABLE_ARGS,)

    id: Mapped[int] = mapped_column(PK_BIGINT, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    contact_email: Mapped[Optional[str]] = mapped_column(String(190), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now, onupdate=utc_now
    )

    categories: Mapped[list[IssueCategory]] = relationship(
        "IssueCategory", back_populates="default_department"
    )
    assignments: Mapped[list[ReportAssignment]] = relationship(
        "ReportAssignment", back_populates="department"
    )
    officer_links: Mapped[list[OfficerDepartment]] = relationship(
        "OfficerDepartment", back_populates="department"
    )


class IssueCategory(Base):
    """Controlled civic issue categories (7 approved MVP categories)."""

    __tablename__ = "issue_categories"
    __table_args__ = (
        Index("ix_issue_categories_default_department_id", "default_department_id"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(PK_BIGINT, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    default_department_id: Mapped[Optional[int]] = mapped_column(
        PK_BIGINT,
        ForeignKey("departments.id", ondelete="SET NULL"),
        nullable=True,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now, onupdate=utc_now
    )

    default_department: Mapped[Optional[Department]] = relationship(
        "Department", back_populates="categories"
    )
    reports: Mapped[list[CivicReport]] = relationship(
        "CivicReport", back_populates="category"
    )
