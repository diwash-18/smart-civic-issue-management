from enum import StrEnum


class RoleName(StrEnum):
    """Approved MVP user roles (DEC-03 / SRS v1.1 Sec 4)."""

    CITIZEN = "CITIZEN"
    OFFICER = "OFFICER"
    ADMIN = "ADMIN"


class ReportStatus(StrEnum):
    """Exact 10 civic report statuses from SRS v1.1 Section 5.2 (DEC-07).

    Note: VERIFIED is intentionally NOT included per approved decision DEC-07.
    """

    SUBMITTED = "SUBMITTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    NEEDS_INFORMATION = "NEEDS_INFORMATION"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    ON_HOLD = "ON_HOLD"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"
    REJECTED = "REJECTED"
    REOPENED = "REOPENED"


ALLOWED_STATUS_TRANSITIONS: dict[ReportStatus, frozenset[ReportStatus]] = {
    ReportStatus.SUBMITTED: frozenset(
        {ReportStatus.UNDER_REVIEW, ReportStatus.REJECTED}
    ),
    ReportStatus.UNDER_REVIEW: frozenset(
        {
            ReportStatus.ASSIGNED,
            ReportStatus.NEEDS_INFORMATION,
            ReportStatus.REJECTED,
        }
    ),
    ReportStatus.NEEDS_INFORMATION: frozenset({ReportStatus.UNDER_REVIEW}),
    ReportStatus.ASSIGNED: frozenset(
        {ReportStatus.IN_PROGRESS, ReportStatus.ON_HOLD}
    ),
    ReportStatus.IN_PROGRESS: frozenset(
        {ReportStatus.RESOLVED, ReportStatus.ON_HOLD}
    ),
    ReportStatus.ON_HOLD: frozenset(
        {ReportStatus.ASSIGNED, ReportStatus.IN_PROGRESS}
    ),
    ReportStatus.RESOLVED: frozenset(
        {ReportStatus.CLOSED, ReportStatus.REOPENED}
    ),
    ReportStatus.CLOSED: frozenset({ReportStatus.REOPENED}),
    ReportStatus.REJECTED: frozenset(),
    ReportStatus.REOPENED: frozenset(
        {ReportStatus.ASSIGNED, ReportStatus.IN_PROGRESS}
    ),
}


class PriorityLevel(StrEnum):
    """Approved priority levels (no CRITICAL without approved policy)."""

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class CommentVisibility(StrEnum):
    """Comment visibility tiers separating citizen updates from internal notes."""

    PUBLIC = "PUBLIC"
    INTERNAL = "INTERNAL"


class DuplicateReviewStatus(StrEnum):
    """Human officer review outcomes for duplicate-candidate pairs."""

    PENDING = "PENDING"
    CONFIRMED_DUPLICATE = "CONFIRMED_DUPLICATE"
    NOT_DUPLICATE = "NOT_DUPLICATE"
