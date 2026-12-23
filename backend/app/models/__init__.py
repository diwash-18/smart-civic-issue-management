"""SQLAlchemy ORM model registry.

Importing this module registers all database models onto `Base.metadata`
so Alembic autogenerate and test fixtures discover every table consistently.
"""

from app.models.analytics import AuditLog, ModelPredictionLog, ReportDuplicate
from app.models.enums import (
    ALLOWED_STATUS_TRANSITIONS,
    CommentVisibility,
    DuplicateReviewStatus,
    PriorityLevel,
    ReportStatus,
    RoleName,
)
from app.models.master_data import Department, IssueCategory, Ward
from app.models.report import (
    CivicReport,
    IssueComment,
    ReportAssignment,
    ReportAttachment,
    ReportStatusHistory,
)
from app.models.role import Role
from app.models.user import OfficerDepartment, OfficerWard, User

__all__ = [
    # Enums & transition map
    "RoleName",
    "ReportStatus",
    "ALLOWED_STATUS_TRANSITIONS",
    "PriorityLevel",
    "CommentVisibility",
    "DuplicateReviewStatus",
    # Models (15 tables)
    "Role",
    "User",
    "OfficerWard",
    "OfficerDepartment",
    "Ward",
    "Department",
    "IssueCategory",
    "CivicReport",
    "ReportAttachment",
    "ReportAssignment",
    "ReportStatusHistory",
    "IssueComment",
    "ReportDuplicate",
    "ModelPredictionLog",
    "AuditLog",
]
