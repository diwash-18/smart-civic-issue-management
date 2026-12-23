from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Any, Optional

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    JSON,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base
from app.models.base import MYSQL_TABLE_ARGS, PK_BIGINT, sql_enum_values, utc_now
from app.models.enums import DuplicateReviewStatus

if TYPE_CHECKING:
    from app.models.report import CivicReport
    from app.models.user import User


class ReportDuplicate(Base):
    """Candidate duplicate report pairs and human officer review decisions."""

    __tablename__ = "report_duplicates"
    __table_args__ = (
        UniqueConstraint(
            "report_id",
            "candidate_report_id",
            name="uq_report_duplicates_pair",
        ),
        # Enforce ordered pairs so neither self-pairs nor reversed duplicates exist.
        CheckConstraint(
            "report_id < candidate_report_id",
            name="ck_report_duplicates_ordered_pair",
        ),
        CheckConstraint(
            "similarity_score >= 0 AND similarity_score <= 1",
            name="ck_report_duplicates_score_range",
        ),
        CheckConstraint(
            f"review_status IN ({sql_enum_values(DuplicateReviewStatus)})",
            name="ck_report_duplicates_review_status_valid",
        ),
        Index("ix_report_duplicates_candidate_id", "candidate_report_id"),
        Index("ix_report_duplicates_reviewed_by", "reviewed_by"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(PK_BIGINT, primary_key=True, autoincrement=True)
    report_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("civic_reports.id", ondelete="RESTRICT"),
        nullable=False,
    )
    candidate_report_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("civic_reports.id", ondelete="RESTRICT"),
        nullable=False,
    )
    similarity_score: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    review_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=DuplicateReviewStatus.PENDING.value,
    )
    reviewed_by: Mapped[Optional[int]] = mapped_column(
        PK_BIGINT,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=True,
    )
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now
    )

    report: Mapped[CivicReport] = relationship(
        "CivicReport",
        back_populates="duplicate_links_as_source",
        foreign_keys=[report_id],
    )
    candidate_report: Mapped[CivicReport] = relationship(
        "CivicReport",
        back_populates="duplicate_links_as_candidate",
        foreign_keys=[candidate_report_id],
    )
    reviewer: Mapped[Optional[User]] = relationship(
        "User", back_populates="duplicate_reviews"
    )


class ModelPredictionLog(Base):
    """Versioned audit record of ML or rule-based priority predictions."""

    __tablename__ = "model_prediction_logs"
    __table_args__ = (
        CheckConstraint(
            "confidence_score IS NULL OR (confidence_score >= 0 AND confidence_score <= 1)",
            name="ck_model_prediction_logs_confidence_range",
        ),
        Index("ix_model_prediction_logs_report_id", "report_id"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(PK_BIGINT, primary_key=True, autoincrement=True)
    report_id: Mapped[int] = mapped_column(
        PK_BIGINT,
        ForeignKey("civic_reports.id", ondelete="RESTRICT"),
        nullable=False,
    )
    model_name: Mapped[str] = mapped_column(String(80), nullable=False)
    model_version: Mapped[str] = mapped_column(String(40), nullable=False)
    predicted_label: Mapped[str] = mapped_column(String(30), nullable=False)
    confidence_score: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(5, 4), nullable=True
    )
    feature_summary: Mapped[Optional[dict[str, Any]]] = mapped_column(
        JSON, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now
    )

    report: Mapped[CivicReport] = relationship(
        "CivicReport", back_populates="prediction_logs"
    )


class AuditLog(Base):
    """Immutable audit log for sensitive, administrative, and security events."""

    __tablename__ = "audit_logs"
    __table_args__ = (
        Index("ix_audit_logs_actor_user_id", "actor_user_id"),
        Index("ix_audit_logs_action", "action"),
        Index("ix_audit_logs_created_at", "created_at"),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(PK_BIGINT, primary_key=True, autoincrement=True)
    actor_user_id: Mapped[Optional[int]] = mapped_column(
        PK_BIGINT,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    metadata_json: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    ip_hash: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now
    )

    actor: Mapped[Optional[User]] = relationship("User", back_populates="audit_logs")
