"""Initial database schema for Smart Civic Issue Management System.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-21

Tables (15):
- roles, users, wards, departments, issue_categories
- officer_wards, officer_departments
- civic_reports, report_attachments, report_assignments, report_status_history, issue_comments
- report_duplicates, model_prediction_logs, audit_logs

Note: `notifications` is intentionally deferred pending DEC-09 approval.
No municipal wards, departments, or synthetic records are inserted by this migration.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "0001_initial_schema"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

MYSQL_OPTS: dict[str, str] = {
    "mysql_engine": "InnoDB",
    "mysql_charset": "utf8mb4",
    "mysql_collate": "utf8mb4_unicode_ci",
}


def upgrade() -> None:
    """Create all 15 initial schema tables."""
    op.create_table(
        "roles",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=30), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint(
            "name IN ('CITIZEN', 'OFFICER', 'ADMIN')",
            name="ck_roles_name_valid",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
        **MYSQL_OPTS,
    )

    op.create_table(
        "wards",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("municipality_name", sa.String(length=150), nullable=False),
        sa.Column("ward_number", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=True),
        sa.Column("boundary_geojson", sa.JSON(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint("ward_number >= 1", name="ck_wards_number_positive"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "municipality_name", "ward_number", name="uq_wards_municipality_number"
        ),
        **MYSQL_OPTS,
    )

    op.create_table(
        "departments",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("contact_email", sa.String(length=190), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
        **MYSQL_OPTS,
    )

    op.create_table(
        "users",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("role_id", sa.BigInteger(), nullable=False),
        sa.Column("full_name", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=190), nullable=False),
        sa.Column("phone", sa.String(length=25), nullable=True),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("is_synthetic", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["role_id"], ["roles.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
        **MYSQL_OPTS,
    )
    op.create_index("ix_users_role_id", "users", ["role_id"], unique=False)

    op.create_table(
        "issue_categories",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("default_department_id", sa.BigInteger(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["default_department_id"], ["departments.id"], ondelete="SET NULL"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
        **MYSQL_OPTS,
    )
    op.create_index(
        "ix_issue_categories_default_department_id",
        "issue_categories",
        ["default_department_id"],
        unique=False,
    )

    op.create_table(
        "officer_wards",
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("ward_id", sa.BigInteger(), nullable=False),
        sa.Column("assigned_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["ward_id"], ["wards.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("user_id", "ward_id"),
        **MYSQL_OPTS,
    )
    op.create_index(
        "ix_officer_wards_ward_id", "officer_wards", ["ward_id"], unique=False
    )

    op.create_table(
        "officer_departments",
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("department_id", sa.BigInteger(), nullable=False),
        sa.Column("assigned_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["department_id"], ["departments.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "department_id"),
        **MYSQL_OPTS,
    )
    op.create_index(
        "ix_officer_departments_department_id",
        "officer_departments",
        ["department_id"],
        unique=False,
    )

    op.create_table(
        "civic_reports",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("reference_code", sa.String(length=32), nullable=False),
        sa.Column("reporter_id", sa.BigInteger(), nullable=False),
        sa.Column("category_id", sa.BigInteger(), nullable=False),
        sa.Column("ward_id", sa.BigInteger(), nullable=False),
        sa.Column("title", sa.String(length=150), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("location_text", sa.String(length=255), nullable=True),
        sa.Column("latitude", sa.Numeric(precision=9, scale=6), nullable=True),
        sa.Column("longitude", sa.Numeric(precision=9, scale=6), nullable=True),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("official_priority", sa.String(length=15), nullable=True),
        sa.Column("model_priority", sa.String(length=15), nullable=True),
        sa.Column("is_synthetic", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("resolved_at", sa.DateTime(), nullable=True),
        sa.CheckConstraint(
            "status IN ('SUBMITTED', 'UNDER_REVIEW', 'NEEDS_INFORMATION', 'ASSIGNED', "
            "'IN_PROGRESS', 'ON_HOLD', 'RESOLVED', 'CLOSED', 'REJECTED', 'REOPENED')",
            name="ck_civic_reports_status_valid",
        ),
        sa.CheckConstraint(
            "official_priority IS NULL OR official_priority IN ('LOW', 'MEDIUM', 'HIGH')",
            name="ck_civic_reports_official_priority_valid",
        ),
        sa.CheckConstraint(
            "model_priority IS NULL OR model_priority IN ('LOW', 'MEDIUM', 'HIGH')",
            name="ck_civic_reports_model_priority_valid",
        ),
        sa.CheckConstraint(
            "latitude IS NULL OR (latitude >= -90 AND latitude <= 90)",
            name="ck_civic_reports_latitude_range",
        ),
        sa.CheckConstraint(
            "longitude IS NULL OR (longitude >= -180 AND longitude <= 180)",
            name="ck_civic_reports_longitude_range",
        ),
        sa.ForeignKeyConstraint(
            ["category_id"], ["issue_categories.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(["reporter_id"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["ward_id"], ["wards.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("reference_code"),
        **MYSQL_OPTS,
    )
    op.create_index(
        "ix_civic_reports_status_created",
        "civic_reports",
        ["status", "created_at"],
        unique=False,
    )
    op.create_index(
        "ix_civic_reports_ward_category",
        "civic_reports",
        ["ward_id", "category_id"],
        unique=False,
    )
    op.create_index(
        "ix_civic_reports_category_created",
        "civic_reports",
        ["category_id", "created_at"],
        unique=False,
    )
    op.create_index(
        "ix_civic_reports_reporter_id", "civic_reports", ["reporter_id"], unique=False
    )
    op.create_index(
        "ix_civic_reports_synthetic_status",
        "civic_reports",
        ["is_synthetic", "status"],
        unique=False,
    )

    op.create_table(
        "report_attachments",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("report_id", sa.BigInteger(), nullable=False),
        sa.Column("uploaded_by", sa.BigInteger(), nullable=False),
        sa.Column("storage_key", sa.String(length=255), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("mime_type", sa.String(length=100), nullable=False),
        sa.Column("file_size", sa.BigInteger(), nullable=False),
        sa.Column("uploaded_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint(
            "file_size > 0", name="ck_report_attachments_size_positive"
        ),
        sa.ForeignKeyConstraint(
            ["report_id"], ["civic_reports.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["uploaded_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("storage_key"),
        **MYSQL_OPTS,
    )
    op.create_index(
        "ix_report_attachments_report_id",
        "report_attachments",
        ["report_id"],
        unique=False,
    )
    op.create_index(
        "ix_report_attachments_uploaded_by",
        "report_attachments",
        ["uploaded_by"],
        unique=False,
    )

    op.create_table(
        "report_assignments",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("report_id", sa.BigInteger(), nullable=False),
        sa.Column("department_id", sa.BigInteger(), nullable=False),
        sa.Column("officer_id", sa.BigInteger(), nullable=True),
        sa.Column("assigned_by", sa.BigInteger(), nullable=False),
        sa.Column("assignment_note", sa.Text(), nullable=True),
        sa.Column("assigned_at", sa.DateTime(), nullable=False),
        sa.Column("ended_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["assigned_by"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["department_id"], ["departments.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(["officer_id"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["report_id"], ["civic_reports.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
        **MYSQL_OPTS,
    )
    op.create_index(
        "ix_report_assignments_report_id",
        "report_assignments",
        ["report_id"],
        unique=False,
    )
    op.create_index(
        "ix_report_assignments_department_id",
        "report_assignments",
        ["department_id"],
        unique=False,
    )
    op.create_index(
        "ix_report_assignments_assigned_by",
        "report_assignments",
        ["assigned_by"],
        unique=False,
    )
    op.create_index(
        "ix_report_assignments_officer_active",
        "report_assignments",
        ["officer_id", "ended_at"],
        unique=False,
    )

    op.create_table(
        "report_status_history",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("report_id", sa.BigInteger(), nullable=False),
        sa.Column("changed_by", sa.BigInteger(), nullable=False),
        sa.Column("old_status", sa.String(length=30), nullable=True),
        sa.Column("new_status", sa.String(length=30), nullable=False),
        sa.Column("public_note", sa.Text(), nullable=True),
        sa.Column("internal_note", sa.Text(), nullable=True),
        sa.Column("changed_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint(
            "old_status IS NULL OR old_status IN ('SUBMITTED', 'UNDER_REVIEW', 'NEEDS_INFORMATION', "
            "'ASSIGNED', 'IN_PROGRESS', 'ON_HOLD', 'RESOLVED', 'CLOSED', 'REJECTED', 'REOPENED')",
            name="ck_report_status_history_old_valid",
        ),
        sa.CheckConstraint(
            "new_status IN ('SUBMITTED', 'UNDER_REVIEW', 'NEEDS_INFORMATION', 'ASSIGNED', "
            "'IN_PROGRESS', 'ON_HOLD', 'RESOLVED', 'CLOSED', 'REJECTED', 'REOPENED')",
            name="ck_report_status_history_new_valid",
        ),
        sa.ForeignKeyConstraint(["changed_by"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["report_id"], ["civic_reports.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
        **MYSQL_OPTS,
    )
    op.create_index(
        "ix_report_status_history_report_changed",
        "report_status_history",
        ["report_id", "changed_at"],
        unique=False,
    )
    op.create_index(
        "ix_report_status_history_changed_by",
        "report_status_history",
        ["changed_by"],
        unique=False,
    )

    op.create_table(
        "issue_comments",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("report_id", sa.BigInteger(), nullable=False),
        sa.Column("author_id", sa.BigInteger(), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("visibility", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint(
            "visibility IN ('PUBLIC', 'INTERNAL')",
            name="ck_issue_comments_visibility_valid",
        ),
        sa.ForeignKeyConstraint(["author_id"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["report_id"], ["civic_reports.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
        **MYSQL_OPTS,
    )
    op.create_index(
        "ix_issue_comments_report_visibility",
        "issue_comments",
        ["report_id", "visibility", "created_at"],
        unique=False,
    )
    op.create_index(
        "ix_issue_comments_author_id", "issue_comments", ["author_id"], unique=False
    )

    op.create_table(
        "report_duplicates",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("report_id", sa.BigInteger(), nullable=False),
        sa.Column("candidate_report_id", sa.BigInteger(), nullable=False),
        sa.Column("similarity_score", sa.Numeric(precision=5, scale=4), nullable=False),
        sa.Column("review_status", sa.String(length=30), nullable=False),
        sa.Column("reviewed_by", sa.BigInteger(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint(
            "report_id < candidate_report_id",
            name="ck_report_duplicates_ordered_pair",
        ),
        sa.CheckConstraint(
            "similarity_score >= 0 AND similarity_score <= 1",
            name="ck_report_duplicates_score_range",
        ),
        sa.CheckConstraint(
            "review_status IN ('PENDING', 'CONFIRMED_DUPLICATE', 'NOT_DUPLICATE')",
            name="ck_report_duplicates_review_status_valid",
        ),
        sa.ForeignKeyConstraint(
            ["candidate_report_id"], ["civic_reports.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(
            ["report_id"], ["civic_reports.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(["reviewed_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "report_id", "candidate_report_id", name="uq_report_duplicates_pair"
        ),
        **MYSQL_OPTS,
    )
    op.create_index(
        "ix_report_duplicates_candidate_id",
        "report_duplicates",
        ["candidate_report_id"],
        unique=False,
    )
    op.create_index(
        "ix_report_duplicates_reviewed_by",
        "report_duplicates",
        ["reviewed_by"],
        unique=False,
    )

    op.create_table(
        "model_prediction_logs",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("report_id", sa.BigInteger(), nullable=False),
        sa.Column("model_name", sa.String(length=80), nullable=False),
        sa.Column("model_version", sa.String(length=40), nullable=False),
        sa.Column("predicted_label", sa.String(length=30), nullable=False),
        sa.Column("confidence_score", sa.Numeric(precision=5, scale=4), nullable=True),
        sa.Column("feature_summary", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint(
            "confidence_score IS NULL OR (confidence_score >= 0 AND confidence_score <= 1)",
            name="ck_model_prediction_logs_confidence_range",
        ),
        sa.ForeignKeyConstraint(
            ["report_id"], ["civic_reports.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
        **MYSQL_OPTS,
    )
    op.create_index(
        "ix_model_prediction_logs_report_id",
        "model_prediction_logs",
        ["report_id"],
        unique=False,
    )

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("actor_user_id", sa.BigInteger(), nullable=True),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("entity_type", sa.String(length=80), nullable=False),
        sa.Column("entity_id", sa.String(length=64), nullable=True),
        sa.Column("metadata_json", sa.JSON(), nullable=True),
        sa.Column("ip_hash", sa.String(length=128), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["actor_user_id"], ["users.id"], ondelete="SET NULL"
        ),
        sa.PrimaryKeyConstraint("id"),
        **MYSQL_OPTS,
    )
    op.create_index(
        "ix_audit_logs_actor_user_id", "audit_logs", ["actor_user_id"], unique=False
    )
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"], unique=False)
    op.create_index(
        "ix_audit_logs_created_at", "audit_logs", ["created_at"], unique=False
    )


def downgrade() -> None:
    """Drop all 15 initial schema tables in reverse dependency order."""
    op.drop_index("ix_audit_logs_created_at", table_name="audit_logs")
    op.drop_index("ix_audit_logs_action", table_name="audit_logs")
    op.drop_index("ix_audit_logs_actor_user_id", table_name="audit_logs")
    op.drop_table("audit_logs")

    op.drop_index(
        "ix_model_prediction_logs_report_id", table_name="model_prediction_logs"
    )
    op.drop_table("model_prediction_logs")

    op.drop_index("ix_report_duplicates_reviewed_by", table_name="report_duplicates")
    op.drop_index("ix_report_duplicates_candidate_id", table_name="report_duplicates")
    op.drop_table("report_duplicates")

    op.drop_index("ix_issue_comments_author_id", table_name="issue_comments")
    op.drop_index("ix_issue_comments_report_visibility", table_name="issue_comments")
    op.drop_table("issue_comments")

    op.drop_index(
        "ix_report_status_history_changed_by", table_name="report_status_history"
    )
    op.drop_index(
        "ix_report_status_history_report_changed", table_name="report_status_history"
    )
    op.drop_table("report_status_history")

    op.drop_index(
        "ix_report_assignments_officer_active", table_name="report_assignments"
    )
    op.drop_index(
        "ix_report_assignments_assigned_by", table_name="report_assignments"
    )
    op.drop_index(
        "ix_report_assignments_department_id", table_name="report_assignments"
    )
    op.drop_index("ix_report_assignments_report_id", table_name="report_assignments")
    op.drop_table("report_assignments")

    op.drop_index("ix_report_attachments_uploaded_by", table_name="report_attachments")
    op.drop_index("ix_report_attachments_report_id", table_name="report_attachments")
    op.drop_table("report_attachments")

    op.drop_index("ix_civic_reports_synthetic_status", table_name="civic_reports")
    op.drop_index("ix_civic_reports_reporter_id", table_name="civic_reports")
    op.drop_index("ix_civic_reports_category_created", table_name="civic_reports")
    op.drop_index("ix_civic_reports_ward_category", table_name="civic_reports")
    op.drop_index("ix_civic_reports_status_created", table_name="civic_reports")
    op.drop_table("civic_reports")

    op.drop_index(
        "ix_officer_departments_department_id", table_name="officer_departments"
    )
    op.drop_table("officer_departments")

    op.drop_index("ix_officer_wards_ward_id", table_name="officer_wards")
    op.drop_table("officer_wards")

    op.drop_index(
        "ix_issue_categories_default_department_id", table_name="issue_categories"
    )
    op.drop_table("issue_categories")

    op.drop_index("ix_users_role_id", table_name="users")
    op.drop_table("users")

    op.drop_table("departments")
    op.drop_table("wards")
    op.drop_table("roles")
