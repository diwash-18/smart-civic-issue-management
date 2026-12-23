# Database Design — Smart Civic Issue Management and Predictive Analytics System

> **Status:** Finalized Database Foundation Specification (Approved `DEC-01`–`DEC-08`, Partially Approved `DEC-21`)  
> **Database Engine:** MySQL 8+ (`ENGINE=InnoDB`, `DEFAULT CHARSET=utf8mb4`, `COLLATE=utf8mb4_unicode_ci`)  
> **ORM / Migrations:** SQLAlchemy 2.x Declarative Models + Alembic  
> **Timestamp Convention:** All timestamps stored as **UTC** (`DATETIME`, timezone-naive UTC values). Converted to Nepal local time (`UTC+05:45`) only in the presentation layer.  
> **Pilot Municipality:** Chandragiri Municipality, Kathmandu District, Bagmati Province, Nepal *(all official wards supported via database records; no hardcoded or invented wards/departments).*  

---

## 1. Reconciliation of 14-Table (`agent.md`) vs. 11-Table (SRS v1.1) Proposals

This finalized schema uses **15 purposeful, normalized tables** with zero redundant or speculative tables:

| Resolution Decision | Choice Made | Reason |
|---|---|---|
| Core report naming | `civic_reports`, `report_attachments`, `report_assignments`, `report_status_history`, `report_duplicates` | Matches SRS v1.1 domain language cleanly. |
| `roles` lookup table | **Included** (with single `User` model + `role_id` FK) | Avoids brittle role string duplication; satisfies single-`User` RBAC cleanly. |
| `issue_comments` table | **Included** | Supports citizen clarifications (`PUBLIC`) and officer-only notes (`INTERNAL`) outside status changes. |
| `model_prediction_logs` table | **Included** | Tracks model name, version, predicted label, optional confidence, and safe feature summary for honest ML evaluation/audit. |
| `audit_logs` table | **Included** | Mandatory for privileged/admin/security accountability (`FR-13`). |
| `officer_wards` & `officer_departments` | **Included** (M:N join tables) | Required by approved `DEC-08`: officers are restricted by assigned wards **and** departments (supports single or multiple assignments). |
| `notifications` table | **Deferred** (not created in this phase) | `DEC-09` (in-app notifications MVP vs. deferred) has not been approved yet. |
| Payment / monetary tables | **Not included** | Out of scope for MVP (no monetary fields exist; `DECIMAL` is used for coordinates and ML scores). |

---

## 2. Final Table List (15 Tables)

| # | Table | Category | Purpose |
|---|---|---|---|
| 1 | `roles` | Identity & RBAC | Lookup table for MVP roles: `CITIZEN`, `OFFICER`, `ADMIN`. |
| 2 | `users` | Identity & RBAC | Single account table for citizens, officers, and administrators. |
| 3 | `wards` | Master Data | Official municipal wards (dynamic; supports all official wards of Chandragiri Municipality). |
| 4 | `departments` | Master Data | Official municipal departments/units (verified before seeding). |
| 5 | `issue_categories` | Master Data | Approved civic issue categories (7 approved MVP categories seeded). |
| 6 | `officer_wards` | Officer Scoping | Many-to-many assignment of officers to authorized wards (`DEC-08`). |
| 7 | `officer_departments` | Officer Scoping | Many-to-many assignment of officers to authorized departments (`DEC-08`). |
| 8 | `civic_reports` | Core Domain | Main civic issue reports submitted by authenticated citizens. |
| 9 | `report_attachments` | Core Domain | Metadata for uploaded image/evidence files (bytes stored outside DB). |
| 10 | `report_assignments` | Workflow History | Full assignment/reassignment history (department and/or officer). |
| 11 | `report_status_history` | Workflow History | Append-only timeline of every status change with separate public/internal notes. |
| 12 | `issue_comments` | Communication | Separate `PUBLIC` clarifications and `INTERNAL` staff-only notes. |
| 13 | `report_duplicates` | Decision Support | Candidate duplicate pairs (`TF-IDF + Cosine`) and human officer review decisions. |
| 14 | `model_prediction_logs` | Decision Support | Versioned audit log of ML/rule priority predictions. |
| 15 | `audit_logs` | Security & Audit | Immutable record of sensitive/administrative actions. |

---

## 3. Detailed Table Schemas

> **Primary Key Portability Note:** All auto-incrementing surrogate keys use `BIGINT` on MySQL 8+ (`PK_BIGINT = BigInteger().with_variant(Integer(), "sqlite")`), ensuring full compatibility with SQLite during isolated automated testing while producing `BIGINT AUTO_INCREMENT` on MySQL.

### 3.1 `roles`
| Column | Type | Nullable | Constraints / Default | Description |
|---|---|---|---|---|
| `id` | `BIGINT` | NO | PK, AUTO_INCREMENT | Surrogate key |
| `name` | `VARCHAR(30)` | NO | UNIQUE, CHECK in (`CITIZEN`, `OFFICER`, `ADMIN`) | Role identifier |
| `description` | `VARCHAR(255)` | YES | NULL | Role description |
| `created_at` | `DATETIME` | NO | UTC | Creation timestamp |

### 3.2 `users`
| Column | Type | Nullable | Constraints / Default | Description |
|---|---|---|---|---|
| `id` | `BIGINT` | NO | PK, AUTO_INCREMENT | Surrogate key |
| `role_id` | `BIGINT` | NO | FK → `roles.id` (`ON DELETE RESTRICT`), INDEX | Single RBAC role |
| `full_name` | `VARCHAR(120)` | NO | — | User's display/legal name |
| `email` | `VARCHAR(190)` | NO | UNIQUE | Login identifier |
| `phone` | `VARCHAR(25)` | YES | NULL | Optional private contact number |
| `password_hash` | `VARCHAR(255)` | NO | — | Modern hash (never plaintext) |
| `is_active` | `BOOLEAN` | NO | DEFAULT `TRUE` | Soft deactivation flag |
| `is_synthetic` | `BOOLEAN` | NO | DEFAULT `FALSE` | Separates synthetic/demo accounts |
| `created_at` | `DATETIME` | NO | UTC | Creation timestamp |
| `updated_at` | `DATETIME` | NO | UTC | Last update timestamp |

### 3.3 `wards`
| Column | Type | Nullable | Constraints / Default | Description |
|---|---|---|---|---|
| `id` | `BIGINT` | NO | PK, AUTO_INCREMENT | Surrogate key |
| `municipality_name` | `VARCHAR(150)` | NO | `UNIQUE(municipality_name, ward_number)` | e.g., `Chandragiri Municipality` |
| `ward_number` | `INT` | NO | CHECK `ward_number >= 1` | Official ward number (not hardcoded) |
| `name` | `VARCHAR(120)` | YES | NULL | Verified official ward/area name |
| `boundary_geojson` | `JSON` | YES | NULL | Optional official boundary polygon |
| `is_active` | `BOOLEAN` | NO | DEFAULT `TRUE` | Soft deactivation flag |
| `created_at` | `DATETIME` | NO | UTC | Creation timestamp |
| `updated_at` | `DATETIME` | NO | UTC | Last update timestamp |

### 3.4 `departments`
| Column | Type | Nullable | Constraints / Default | Description |
|---|---|---|---|---|
| `id` | `BIGINT` | NO | PK, AUTO_INCREMENT | Surrogate key |
| `name` | `VARCHAR(120)` | NO | UNIQUE | Verified municipal department name |
| `description` | `TEXT` | YES | NULL | Scope of responsibilities |
| `contact_email` | `VARCHAR(190)` | YES | NULL | Verified official contact email |
| `is_active` | `BOOLEAN` | NO | DEFAULT `TRUE` | Soft deactivation flag |
| `created_at` | `DATETIME` | NO | UTC | Creation timestamp |
| `updated_at` | `DATETIME` | NO | UTC | Last update timestamp |

### 3.5 `issue_categories`
| Column | Type | Nullable | Constraints / Default | Description |
|---|---|---|---|---|
| `id` | `BIGINT` | NO | PK, AUTO_INCREMENT | Surrogate key |
| `name` | `VARCHAR(100)` | NO | UNIQUE | Category name (e.g., `Road`, `Waste`, …) |
| `description` | `TEXT` | YES | NULL | Full category description |
| `default_department_id` | `BIGINT` | YES | FK → `departments.id` (`ON DELETE SET NULL`), INDEX | Nullable until departments verified |
| `is_active` | `BOOLEAN` | NO | DEFAULT `TRUE` | Soft deactivation flag |
| `created_at` | `DATETIME` | NO | UTC | Creation timestamp |
| `updated_at` | `DATETIME` | NO | UTC | Last update timestamp |

### 3.6 `officer_wards`
| Column | Type | Nullable | Constraints / Default | Description |
|---|---|---|---|---|
| `user_id` | `BIGINT` | NO | PK, FK → `users.id` (`ON DELETE CASCADE`) | Officer user ID |
| `ward_id` | `BIGINT` | NO | PK, FK → `wards.id` (`ON DELETE RESTRICT`), INDEX | Assigned ward ID |
| `assigned_at` | `DATETIME` | NO | UTC | Assignment timestamp |

### 3.7 `officer_departments`
| Column | Type | Nullable | Constraints / Default | Description |
|---|---|---|---|---|
| `user_id` | `BIGINT` | NO | PK, FK → `users.id` (`ON DELETE CASCADE`) | Officer user ID |
| `department_id` | `BIGINT` | NO | PK, FK → `departments.id` (`ON DELETE RESTRICT`), INDEX | Assigned department ID |
| `assigned_at` | `DATETIME` | NO | UTC | Assignment timestamp |

### 3.8 `civic_reports`
| Column | Type | Nullable | Constraints / Default | Description |
|---|---|---|---|---|
| `id` | `BIGINT` | NO | PK, AUTO_INCREMENT | Surrogate key |
| `reference_code` | `VARCHAR(32)` | NO | UNIQUE | Non-guessable tracking code (`DEC-04`) |
| `reporter_id` | `BIGINT` | NO | FK → `users.id` (`ON DELETE RESTRICT`), INDEX | Authenticated citizen (`DEC-05`: no guests) |
| `category_id` | `BIGINT` | NO | FK → `issue_categories.id` (`ON DELETE RESTRICT`) | Issue category |
| `ward_id` | `BIGINT` | NO | FK → `wards.id` (`ON DELETE RESTRICT`) | Ward location |
| `title` | `VARCHAR(150)` | NO | — | Short report summary |
| `description` | `TEXT` | NO | — | Detailed description |
| `location_text` | `VARCHAR(255)` | YES | NULL | Landmark / approximate location |
| `latitude` | `DECIMAL(9,6)` | YES | NULL, CHECK `-90 <= latitude <= 90` | Optional latitude |
| `longitude` | `DECIMAL(9,6)` | YES | NULL, CHECK `-180 <= longitude <= 180` | Optional longitude |
| `status` | `VARCHAR(30)` | NO | DEFAULT `'SUBMITTED'`, CHECK in 10 SRS statuses | Current lifecycle status |
| `official_priority` | `VARCHAR(15)` | YES | NULL, CHECK in (`LOW`,`MEDIUM`,`HIGH`) | Staff-decided priority |
| `model_priority` | `VARCHAR(15)` | YES | NULL, CHECK in (`LOW`,`MEDIUM`,`HIGH`) | Advisory ML/rule priority |
| `is_synthetic` | `BOOLEAN` | NO | DEFAULT `FALSE` | Synthetic/demo data isolation flag |
| `created_at` | `DATETIME` | NO | UTC | Submission timestamp |
| `updated_at` | `DATETIME` | NO | UTC | Last update timestamp |
| `resolved_at` | `DATETIME` | YES | NULL | Resolution timestamp (UTC) |

**Indexes on `civic_reports`:**
- `uq_civic_reports_reference_code` (UNIQUE on `reference_code`)
- `ix_civic_reports_status_created` (`status`, `created_at`)
- `ix_civic_reports_ward_category` (`ward_id`, `category_id`)
- `ix_civic_reports_category_created` (`category_id`, `created_at`)
- `ix_civic_reports_reporter_id` (`reporter_id`)
- `ix_civic_reports_synthetic_status` (`is_synthetic`, `status`)

### 3.9 `report_attachments`
| Column | Type | Nullable | Constraints / Default | Description |
|---|---|---|---|---|
| `id` | `BIGINT` | NO | PK, AUTO_INCREMENT | Surrogate key |
| `report_id` | `BIGINT` | NO | FK → `civic_reports.id` (`ON DELETE CASCADE`), INDEX | Owning report |
| `uploaded_by` | `BIGINT` | NO | FK → `users.id` (`ON DELETE RESTRICT`), INDEX | Uploading user |
| `storage_key` | `VARCHAR(255)` | NO | UNIQUE | Safe server-renamed path/key |
| `original_filename` | `VARCHAR(255)` | NO | — | Sanitized original filename |
| `mime_type` | `VARCHAR(100)` | NO | — | Validated MIME type |
| `file_size` | `BIGINT` | NO | CHECK `file_size > 0` | Size in bytes |
| `uploaded_at` | `DATETIME` | NO | UTC | Upload timestamp |

### 3.10 `report_assignments`
| Column | Type | Nullable | Constraints / Default | Description |
|---|---|---|---|---|
| `id` | `BIGINT` | NO | PK, AUTO_INCREMENT | Surrogate key |
| `report_id` | `BIGINT` | NO | FK → `civic_reports.id` (`ON DELETE RESTRICT`), INDEX | Assigned report |
| `department_id` | `BIGINT` | NO | FK → `departments.id` (`ON DELETE RESTRICT`), INDEX | Responsible department |
| `officer_id` | `BIGINT` | YES | FK → `users.id` (`ON DELETE RESTRICT`) | Optional specific officer |
| `assigned_by` | `BIGINT` | NO | FK → `users.id` (`ON DELETE RESTRICT`), INDEX | User making assignment |
| `assignment_note` | `TEXT` | YES | NULL | Optional handoff note |
| `assigned_at` | `DATETIME` | NO | UTC | Start of assignment |
| `ended_at` | `DATETIME` | YES | NULL | End timestamp (NULL = active) |

**Index:** `ix_report_assignments_officer_active` (`officer_id`, `ended_at`)

### 3.11 `report_status_history`
| Column | Type | Nullable | Constraints / Default | Description |
|---|---|---|---|---|
| `id` | `BIGINT` | NO | PK, AUTO_INCREMENT | Surrogate key |
| `report_id` | `BIGINT` | NO | FK → `civic_reports.id` (`ON DELETE RESTRICT`) | Report |
| `changed_by` | `BIGINT` | NO | FK → `users.id` (`ON DELETE RESTRICT`), INDEX | Actor |
| `old_status` | `VARCHAR(30)` | YES | NULL for initial `SUBMITTED`; CHECK in 10 SRS statuses | Previous status |
| `new_status` | `VARCHAR(30)` | NO | CHECK in 10 SRS statuses | New status |
| `public_note` | `TEXT` | YES | NULL | Visible to citizen |
| `internal_note` | `TEXT` | YES | NULL | Staff-only (never sent to citizen) |
| `changed_at` | `DATETIME` | NO | UTC | Change timestamp |

**Index:** `ix_report_status_history_report_changed` (`report_id`, `changed_at`)

### 3.12 `issue_comments`
| Column | Type | Nullable | Constraints / Default | Description |
|---|---|---|---|---|
| `id` | `BIGINT` | NO | PK, AUTO_INCREMENT | Surrogate key |
| `report_id` | `BIGINT` | NO | FK → `civic_reports.id` (`ON DELETE RESTRICT`) | Report |
| `author_id` | `BIGINT` | NO | FK → `users.id` (`ON DELETE RESTRICT`), INDEX | Comment author |
| `body` | `TEXT` | NO | — | Comment content |
| `visibility` | `VARCHAR(20)` | NO | CHECK in (`PUBLIC`, `INTERNAL`) | Access level |
| `created_at` | `DATETIME` | NO | UTC | Creation timestamp |

**Index:** `ix_issue_comments_report_visibility` (`report_id`, `visibility`, `created_at`)

### 3.13 `report_duplicates`
| Column | Type | Nullable | Constraints / Default | Description |
|---|---|---|---|---|
| `id` | `BIGINT` | NO | PK, AUTO_INCREMENT | Surrogate key |
| `report_id` | `BIGINT` | NO | FK → `civic_reports.id` (`ON DELETE RESTRICT`) | Lower report ID in pair |
| `candidate_report_id` | `BIGINT` | NO | FK → `civic_reports.id` (`ON DELETE RESTRICT`) | Higher report ID in pair |
| `similarity_score` | `DECIMAL(5,4)` | NO | CHECK `0 <= similarity_score <= 1` | Cosine similarity score |
| `review_status` | `VARCHAR(30)` | NO | DEFAULT `'PENDING'`, CHECK in (`PENDING`,`CONFIRMED_DUPLICATE`,`NOT_DUPLICATE`) | Officer review outcome |
| `reviewed_by` | `BIGINT` | YES | FK → `users.id` (`ON DELETE RESTRICT`), INDEX | Reviewing officer/admin |
| `reviewed_at` | `DATETIME` | YES | NULL | Review timestamp |
| `created_at` | `DATETIME` | NO | UTC | Detection timestamp |

**Constraints:** `UNIQUE(report_id, candidate_report_id)` + `CHECK(report_id < candidate_report_id)` *(blocks both self-pairs and reversed unordered duplicates).*

### 3.14 `model_prediction_logs`
| Column | Type | Nullable | Constraints / Default | Description |
|---|---|---|---|---|
| `id` | `BIGINT` | NO | PK, AUTO_INCREMENT | Surrogate key |
| `report_id` | `BIGINT` | NO | FK → `civic_reports.id` (`ON DELETE RESTRICT`), INDEX | Target report |
| `model_name` | `VARCHAR(80)` | NO | — | e.g., `random_forest_priority` or `rule_baseline` |
| `model_version` | `VARCHAR(40)` | NO | — | Version string |
| `predicted_label` | `VARCHAR(30)` | NO | — | Predicted priority label |
| `confidence_score` | `DECIMAL(5,4)` | YES | NULL, CHECK `0 <= confidence_score <= 1` | Optional probability/confidence |
| `feature_summary` | `JSON` | YES | NULL | Safe non-PII feature snapshot |
| `created_at` | `DATETIME` | NO | UTC | Prediction timestamp |

### 3.15 `audit_logs`
| Column | Type | Nullable | Constraints / Default | Description |
|---|---|---|---|---|
| `id` | `BIGINT` | NO | PK, AUTO_INCREMENT | Surrogate key |
| `actor_user_id` | `BIGINT` | YES | FK → `users.id` (`ON DELETE SET NULL`), INDEX | Acting user (nullable for system events) |
| `action` | `VARCHAR(100)` | NO | INDEX | Action code (e.g., `USER_DEACTIVATED`) |
| `entity_type` | `VARCHAR(80)` | NO | — | Affected entity name |
| `entity_id` | `VARCHAR(64)` | YES | NULL | Affected entity ID |
| `metadata_json` | `JSON` | YES | NULL | Safe event details (no secrets/passwords/tokens) |
| `ip_hash` | `VARCHAR(128)` | YES | NULL | Optional hashed IP |
| `created_at` | `DATETIME` | NO | UTC, INDEX | Event timestamp |

---

## 4. Relationships and Cardinalities

```mermaid
erDiagram
    ROLES ||--o{ USERS : "1 to many"
    USERS ||--o{ OFFICER_WARDS : "1 to many"
    WARDS ||--o{ OFFICER_WARDS : "1 to many"
    USERS ||--o{ OFFICER_DEPARTMENTS : "1 to many"
    DEPARTMENTS ||--o{ OFFICER_DEPARTMENTS : "1 to many"
    DEPARTMENTS ||--o{ ISSUE_CATEGORIES : "default dept (optional)"
    USERS ||--o{ CIVIC_REPORTS : "submits (reporter)"
    ISSUE_CATEGORIES ||--o{ CIVIC_REPORTS : "classifies"
    WARDS ||--o{ CIVIC_REPORTS : "locates"
    CIVIC_REPORTS ||--o{ REPORT_ATTACHMENTS : "has evidence"
    USERS ||--o{ REPORT_ATTACHMENTS : "uploads"
    CIVIC_REPORTS ||--o{ REPORT_ASSIGNMENTS : "assignment history"
    DEPARTMENTS ||--o{ REPORT_ASSIGNMENTS : "assigned dept"
    USERS ||--o{ REPORT_ASSIGNMENTS : "officer / assigner"
    CIVIC_REPORTS ||--o{ REPORT_STATUS_HISTORY : "append-only timeline"
    USERS ||--o{ REPORT_STATUS_HISTORY : "changed_by"
    CIVIC_REPORTS ||--o{ ISSUE_COMMENTS : "comments & notes"
    USERS ||--o{ ISSUE_COMMENTS : "authors"
    CIVIC_REPORTS ||--o{ REPORT_DUPLICATES : "source / candidate"
    USERS ||--o{ REPORT_DUPLICATES : "reviewed_by"
    CIVIC_REPORTS ||--o{ MODEL_PREDICTION_LOGS : "prediction audit"
    USERS ||--o{ AUDIT_LOGS : "actor (optional)"
```

- **Officer Scoping (`DEC-08`):** `users` ↔ `wards` via `officer_wards` (M:N) and `users` ↔ `departments` via `officer_departments` (M:N). An officer's permitted queue must enforce intersection/scope rules in the backend service layer once API implementation begins.
- **Delete / Update Policy:**
  - `ON DELETE RESTRICT` for all historical, audit, and master-data references (`civic_reports`, `report_assignments`, `report_status_history`, `issue_comments`, `report_duplicates`, `model_prediction_logs`, `users.role_id`, `officer_wards.ward_id`, `officer_departments.department_id`).
  - `ON DELETE SET NULL` where optional reference can safely clear (`issue_categories.default_department_id`, `audit_logs.actor_user_id`).
  - `ON DELETE CASCADE` only for purely dependent link/evidence records (`officer_wards.user_id`, `officer_departments.user_id`, `report_attachments.report_id`).
  - Soft deactivation (`is_active = FALSE`) is the standard operational mechanism for `users`, `wards`, `departments`, and `issue_categories`.

---

## 5. Exact Report Status Values & Permitted Transitions (SRS v1.1 Sec 5.2 — `DEC-07`)

**NO `VERIFIED` status exists in this schema.** Exactly **10 statuses**:

| Status | Meaning | Allowed Next States |
|---|---|---|
| `SUBMITTED` | Citizen has submitted the report (initial state). | `UNDER_REVIEW`, `REJECTED` |
| `UNDER_REVIEW` | Officer is checking the report. | `ASSIGNED`, `NEEDS_INFORMATION`, `REJECTED` |
| `NEEDS_INFORMATION` | More details are required from the citizen. | `UNDER_REVIEW` |
| `ASSIGNED` | A department or officer is responsible. | `IN_PROGRESS`, `ON_HOLD` |
| `IN_PROGRESS` | Work is underway. | `RESOLVED`, `ON_HOLD` |
| `ON_HOLD` | Work is temporarily paused with a reason. | `ASSIGNED`, `IN_PROGRESS` |
| `RESOLVED` | Staff state that the issue has been addressed. | `CLOSED`, `REOPENED` |
| `CLOSED` | Report is completed and closed. | `REOPENED` *(authorized only)* |
| `REJECTED` | Invalid, outside scope, or unsupported (reason required). | *(no normal transition; admin review if needed)* |
| `REOPENED` | Previously resolved/closed issue requires follow-up. | `ASSIGNED`, `IN_PROGRESS` |

---

## 6. Synthetic vs. Actual Municipal Data Separation Strategy

1. **Row-level flag (`is_synthetic`):** Both `users` and `civic_reports` include `is_synthetic BOOLEAN NOT NULL DEFAULT FALSE` (indexed on `civic_reports`). Production/real reports default to `FALSE`; any test/demo/synthetic reports or users must explicitly set `is_synthetic = TRUE`.
2. **Separate seed scripts:**
   - Core seed (`backend/app/db/seed.py`) seeds **only** verified, approved foundational rows:
     - **3 Roles:** `CITIZEN`, `OFFICER`, `ADMIN`
     - **7 Approved Issue Categories:** `Road`, `Waste`, `Drainage`, `Water`, `Streetlight`, `Public Facility`, `Other` *(with `default_department_id = NULL`)*
   - No invented wards, departments, official contacts, or fake municipal reports are inserted by core seed.
   - Any future synthetic/demo dataset must live in a **separate script** (e.g., clearly named `seed_synthetic_demo.py`) and never run automatically on real databases.
3. **Separate databases:** Development/testing databases must remain separate from any live or demonstration municipal dataset.

---

## 7. Unresolved Decisions Affecting Database Usage (Before Seeding / APIs)

- **`DEC-09`:** Whether to add a `notifications` table (currently deferred).
- **`DEC-21` (remaining):** Verified official ward list (numbers/names) for Chandragiri Municipality, verified municipal departments, verified official contact emails, and verified category-to-department mappings.
- **`DEC-16`:** Final field length limits (currently sensible `VARCHAR(150)` title, `VARCHAR(255)` location, `TEXT` description/notes) and Nepal-specific vs. global coordinate bounding checks.
- **`DEC-20`:** Formal data retention/deletion/anonymization schedule.
