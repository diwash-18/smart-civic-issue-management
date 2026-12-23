from decimal import Decimal
from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory
import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.dialects import mysql
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.schema import CreateTable

from app.core.config import Settings
from app.db.database import Base
import app.models  # noqa: F401
from app.db.seed import seed_foundational_data
from app.models import (
    ALLOWED_STATUS_TRANSITIONS,
    CivicReport,
    Department,
    DuplicateReviewStatus,
    IssueCategory,
    OfficerDepartment,
    OfficerWard,
    ReportDuplicate,
    ReportStatus,
    Role,
    RoleName,
    User,
    Ward,
)

EXPECTED_TABLES: set[str] = {
    "roles",
    "users",
    "wards",
    "departments",
    "issue_categories",
    "officer_wards",
    "officer_departments",
    "civic_reports",
    "report_attachments",
    "report_assignments",
    "report_status_history",
    "issue_comments",
    "report_duplicates",
    "model_prediction_logs",
    "audit_logs",
}

EXPECTED_SRS_STATUSES: set[str] = {
    "SUBMITTED",
    "UNDER_REVIEW",
    "NEEDS_INFORMATION",
    "ASSIGNED",
    "IN_PROGRESS",
    "ON_HOLD",
    "RESOLVED",
    "CLOSED",
    "REJECTED",
    "REOPENED",
}


@pytest.fixture()
def test_session() -> Session:
    """Provide an isolated in-memory SQLite session with foreign keys enabled."""
    engine = create_engine("sqlite:///:memory:", future=True)

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    session = factory()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def test_metadata_registers_expected_tables() -> None:
    """Verify all 15 finalized tables are registered on Base.metadata."""
    assert set(Base.metadata.tables.keys()) == EXPECTED_TABLES
    assert "notifications" not in Base.metadata.tables


def test_mysql_ddl_compiles_with_innodb_and_utf8mb4() -> None:
    """Verify every table compiles cleanly for MySQL 8+ with InnoDB & utf8mb4."""
    dialect = mysql.dialect()
    for table in Base.metadata.sorted_tables:
        ddl = str(CreateTable(table).compile(dialect=dialect))
        assert "ENGINE=InnoDB" in ddl, f"{table.name} missing InnoDB"
        assert "utf8mb4" in ddl, f"{table.name} missing utf8mb4"


def test_report_status_enum_matches_exact_ten_srs_statuses() -> None:
    """Verify ReportStatus contains the exact 10 SRS statuses and NO VERIFIED."""
    actual = {status.value for status in ReportStatus}
    assert actual == EXPECTED_SRS_STATUSES
    assert len(actual) == 10
    assert "VERIFIED" not in actual
    assert set(ALLOWED_STATUS_TRANSITIONS.keys()) == set(ReportStatus)


def test_seed_is_idempotent_and_contains_only_approved_data(
    test_session: Session,
) -> None:
    """Verify core seed adds 3 roles + 7 categories safely across repeated runs."""
    first = seed_foundational_data(test_session)
    assert first == {"roles_created": 3, "categories_created": 7}

    second = seed_foundational_data(test_session)
    assert second == {"roles_created": 0, "categories_created": 0}

    roles = {r.name for r in test_session.execute(select(Role)).scalars().all()}
    assert roles == {r.value for r in RoleName}

    categories = test_session.execute(select(IssueCategory)).scalars().all()
    assert {c.name for c in categories} == {
        "Road",
        "Waste",
        "Drainage",
        "Water",
        "Streetlight",
        "Public Facility",
        "Other",
    }
    assert all(c.default_department_id is None for c in categories)

    # Confirm core seed does NOT invent wards, departments, users, or reports.
    assert test_session.execute(select(Ward)).scalars().all() == []
    assert test_session.execute(select(Department)).scalars().all() == []
    assert test_session.execute(select(User)).scalars().all() == []
    assert test_session.execute(select(CivicReport)).scalars().all() == []


def test_officer_scoping_and_report_constraints(test_session: Session) -> None:
    """Verify relationships, officer M:N scoping, and key DB constraints."""
    seed_foundational_data(test_session)
    citizen_role = test_session.execute(
        select(Role).where(Role.name == RoleName.CITIZEN.value)
    ).scalar_one()
    officer_role = test_session.execute(
        select(Role).where(Role.name == RoleName.OFFICER.value)
    ).scalar_one()
    category = test_session.execute(
        select(IssueCategory).where(IssueCategory.name == "Road")
    ).scalar_one()

    # Temporary test-only records clearly flagged synthetic (never municipal seed data).
    ward = Ward(
        municipality_name="Test Municipality (Synthetic)",
        ward_number=1,
        name=None,
    )
    dept = Department(name="Test Department (Synthetic)")
    citizen = User(
        role_id=citizen_role.id,
        full_name="Synthetic Citizen",
        email="citizen@example.test",
        password_hash="hashed-placeholder",
        is_synthetic=True,
    )
    officer = User(
        role_id=officer_role.id,
        full_name="Synthetic Officer",
        email="officer@example.test",
        password_hash="hashed-placeholder",
        is_synthetic=True,
    )
    test_session.add_all([ward, dept, citizen, officer])
    test_session.flush()

    test_session.add(OfficerWard(user_id=officer.id, ward_id=ward.id))
    test_session.add(OfficerDepartment(user_id=officer.id, department_id=dept.id))

    report_a = CivicReport(
        reference_code="CIV-TEST-A1B2C3",
        reporter_id=citizen.id,
        category_id=category.id,
        ward_id=ward.id,
        title="Synthetic road test report A",
        description="Synthetic test description A",
        latitude=Decimal("27.700000"),
        longitude=Decimal("85.300000"),
        status=ReportStatus.SUBMITTED.value,
        is_synthetic=True,
    )
    report_b = CivicReport(
        reference_code="CIV-TEST-D4E5F6",
        reporter_id=citizen.id,
        category_id=category.id,
        ward_id=ward.id,
        title="Synthetic road test report B",
        description="Synthetic test description B",
        status=ReportStatus.UNDER_REVIEW.value,
        is_synthetic=True,
    )
    test_session.add_all([report_a, report_b])
    test_session.commit()

    assert len(officer.officer_ward_links) == 1
    assert len(officer.officer_department_links) == 1
    assert len(citizen.submitted_reports) == 2

    # Reject invalid VERIFIED status at DB CHECK constraint level.
    bad_status_report = CivicReport(
        reference_code="CIV-TEST-BAD001",
        reporter_id=citizen.id,
        category_id=category.id,
        ward_id=ward.id,
        title="Invalid status test",
        description="Must be rejected by DB constraint",
        status="VERIFIED",
        is_synthetic=True,
    )
    test_session.add(bad_status_report)
    with pytest.raises(IntegrityError):
        test_session.flush()
    test_session.rollback()

    # Reject duplicate self-pair in report_duplicates.
    self_dup = ReportDuplicate(
        report_id=report_a.id,
        candidate_report_id=report_a.id,
        similarity_score=Decimal("0.9000"),
        review_status=DuplicateReviewStatus.PENDING.value,
    )
    test_session.add(self_dup)
    with pytest.raises(IntegrityError):
        test_session.flush()
    test_session.rollback()

    # Accept valid ordered duplicate pair.
    low_id, high_id = sorted((report_a.id, report_b.id))
    valid_dup = ReportDuplicate(
        report_id=low_id,
        candidate_report_id=high_id,
        similarity_score=Decimal("0.8250"),
        review_status=DuplicateReviewStatus.PENDING.value,
    )
    test_session.add(valid_dup)
    test_session.commit()

    # Reject duplicate reporter_id = None (guest reporting disabled).
    guest_report = CivicReport(
        reference_code="CIV-TEST-GUEST1",
        reporter_id=None,  # type: ignore[arg-type]
        category_id=category.id,
        ward_id=ward.id,
        title="Guest report test",
        description="Must fail NOT NULL constraint",
        is_synthetic=True,
    )
    test_session.add(guest_report)
    with pytest.raises(IntegrityError):
        test_session.flush()
    test_session.rollback()


def test_alembic_configuration_and_initial_revision() -> None:
    """Verify Alembic config loads cleanly and sees the initial migration head."""
    backend_dir = Path(__file__).resolve().parents[1]
    ini_path = backend_dir / "alembic.ini"
    alembic_cfg = Config(str(ini_path))
    alembic_cfg.set_main_option("script_location", str(backend_dir / "alembic"))

    script = ScriptDirectory.from_config(alembic_cfg)
    assert script.get_heads() == ["0001_initial_schema"]

    rev = script.get_revision("0001_initial_schema")
    assert rev is not None
    assert rev.down_revision is None


def test_settings_builds_mysql_url_without_hardcoded_credentials(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify Settings raises clearly when DB creds are missing and escapes URL safely."""
    for var in (
        "DATABASE_URL",
        "MYSQL_USER",
        "MYSQL_PASSWORD",
        "MYSQL_HOST",
        "MYSQL_DATABASE",
    ):
        monkeypatch.delenv(var, raising=False)

    incomplete = Settings(_env_file=None)
    with pytest.raises(ValueError, match="Missing environment variables"):
        incomplete.get_database_url()

    configured = Settings(
        _env_file=None,
        mysql_user="civic_user",
        mysql_password="p@ss:word/123",
        mysql_host="127.0.0.1",
        mysql_port=3306,
        mysql_database="smart_civic_issue_db",
    )
    url = configured.get_database_url()
    assert url.startswith("mysql+pymysql://")
    assert "charset=utf8mb4" in url
    assert "p%40ss%3Aword%2F123" in url
