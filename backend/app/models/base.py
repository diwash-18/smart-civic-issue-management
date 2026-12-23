from datetime import datetime, timezone
from enum import StrEnum
from typing import Iterable

from sqlalchemy import BigInteger, Integer

# BIGINT on MySQL 8+ and INTEGER on SQLite so AUTOINCREMENT works in isolated tests.
PK_BIGINT = BigInteger().with_variant(Integer(), "sqlite")

# Standard MySQL 8+ table options applied across all models.
MYSQL_TABLE_ARGS: dict[str, str] = {
    "mysql_engine": "InnoDB",
    "mysql_charset": "utf8mb4",
    "mysql_collate": "utf8mb4_unicode_ci",
}


def utc_now() -> datetime:
    """Return current UTC time as a timezone-naive datetime for DATETIME storage."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def sql_enum_values(enum_cls: Iterable[StrEnum]) -> str:
    """Format StrEnum members as a SQL IN-list literal for CHECK constraints."""
    return ", ".join(f"'{member.value}'" for member in enum_cls)
