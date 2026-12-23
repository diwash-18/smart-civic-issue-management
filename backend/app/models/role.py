from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import CheckConstraint, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base
from app.models.base import MYSQL_TABLE_ARGS, PK_BIGINT, sql_enum_values, utc_now
from app.models.enums import RoleName

if TYPE_CHECKING:
    from app.models.user import User


class Role(Base):
    """Lookup table for approved MVP roles: CITIZEN, OFFICER, ADMIN."""

    __tablename__ = "roles"
    __table_args__ = (
        CheckConstraint(
            f"name IN ({sql_enum_values(RoleName)})",
            name="ck_roles_name_valid",
        ),
        MYSQL_TABLE_ARGS,
    )

    id: Mapped[int] = mapped_column(PK_BIGINT, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now
    )

    users: Mapped[list[User]] = relationship("User", back_populates="role")
