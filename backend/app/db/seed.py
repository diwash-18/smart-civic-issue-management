"""Safe, repeatable seed script for verified foundational records ONLY.

Seeds ONLY:
- Three approved MVP roles: CITIZEN, OFFICER, ADMIN
- Seven approved civic issue categories (DEC-21): Road, Waste, Drainage, Water,
  Streetlight, Public Facility, Other

Does NOT seed:
- Invented municipal ward numbers or names
- Invented municipal departments or category-to-department mappings
- Invented official contact details
- Synthetic/demo users or reports (keep synthetic data in a separate script)

Usage (from backend/ after MySQL is configured and migrated):
    python -m app.db.seed
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_session_factory
from app.models.enums import RoleName
from app.models.master_data import IssueCategory
from app.models.role import Role

APPROVED_ROLES: tuple[tuple[RoleName, str], ...] = (
    (RoleName.CITIZEN, "Citizen user who submits and tracks their own civic reports."),
    (
        RoleName.OFFICER,
        "Authorized municipal officer scoped by assigned wards and departments.",
    ),
    (
        RoleName.ADMIN,
        "System administrator managing master data, users, and pilot-wide audits.",
    ),
)

APPROVED_CATEGORIES: tuple[tuple[str, str], ...] = (
    ("Road", "Damaged Roads & Potholes"),
    ("Waste", "Unmanaged Garbage & Waste"),
    ("Drainage", "Blocked Drainage & Sewage"),
    ("Water", "Water-Supply Problems"),
    ("Streetlight", "Broken Streetlights"),
    ("Public Facility", "Public Infrastructure & Facility Problems"),
    ("Other", "Other Local Public-Service Issues"),
)


def seed_roles(db: Session) -> int:
    """Insert missing approved roles without duplicating or overwriting existing rows."""
    created = 0
    for role_name, description in APPROVED_ROLES:
        existing = db.execute(
            select(Role).where(Role.name == role_name.value)
        ).scalar_one_or_none()
        if existing is None:
            db.add(Role(name=role_name.value, description=description))
            created += 1
    return created


def seed_categories(db: Session) -> int:
    """Insert missing approved civic issue categories (no unverified dept mapping)."""
    created = 0
    for name, description in APPROVED_CATEGORIES:
        existing = db.execute(
            select(IssueCategory).where(IssueCategory.name == name)
        ).scalar_one_or_none()
        if existing is None:
            db.add(
                IssueCategory(
                    name=name,
                    description=description,
                    default_department_id=None,
                    is_active=True,
                )
            )
            created += 1
    return created


def seed_foundational_data(db: Session) -> dict[str, int]:
    """Run all approved, repeatable seeders in a single transaction."""
    roles_created = seed_roles(db)
    categories_created = seed_categories(db)
    db.commit()
    return {
        "roles_created": roles_created,
        "categories_created": categories_created,
    }


def main() -> None:
    """CLI entry point for running the foundational seed against configured DB."""
    session_factory = get_session_factory()
    with session_factory() as db:
        result = seed_foundational_data(db)
    print(
        f"Seed completed safely: "
        f"{result['roles_created']} role(s) added, "
        f"{result['categories_created']} category(ies) added."
    )


if __name__ == "__main__":
    main()
