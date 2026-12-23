# Project Requirement Analysis — Smart Civic Issue Management and Predictive Analytics System

> **Status:** Draft for Project Owner Review (Phase 1: Requirements Freeze — NOT yet frozen)  
> **Academic Context:** Tribhuvan University, BCA 8th Semester — Project III  
> **Approved Backend Framework:** Python 3.11+ with **FastAPI** (REST JSON API)  
> **Frontend Framework:** React.js + Vite (JavaScript, responsive web application)  
> **Database:** MySQL 8+ (InnoDB, `utf8mb4`)  
> **Prepared From:**  
> - `agent.md` (593 lines, project implementation rules and AI agent guidelines)  
> - `Smart_Civic_Issue_Management_SRS.pdf.pdf` (SRS Version 1.1, updated 09 December 2026, 31 pages)  
> **Analysis Date:** 2026-12-21  

> [!IMPORTANT]
> This document **does not** modify `agent.md` or the SRS PDF, **does not** create application code or database tables, and **does not** silently resolve conflicts between the two source documents. Every conflict, legacy wording mismatch, and missing requirement is preserved explicitly in **Section 18** with decision IDs (`DEC-01`, `DEC-02`, …) for your approval before moving to System Design.

---

## Table of Contents

1. [Project Overview and Objectives](#1-project-overview-and-objectives)
2. [Problem Statement and Proposed Solution](#2-problem-statement-and-proposed-solution)
3. [Project Scope and Limitations](#3-project-scope-and-limitations)
4. [User Roles and Permissions](#4-user-roles-and-permissions)
5. [Functional Requirements](#5-functional-requirements)
6. [Non-Functional Requirements](#6-non-functional-requirements)
7. [MVP Features and Optional Features](#7-mvp-features-and-optional-features)
8. [System Modules](#8-system-modules)
9. [System Architecture](#9-system-architecture)
10. [Database Entities and Relationships](#10-database-entities-and-relationships)
11. [Civic Report Status Workflow](#11-civic-report-status-workflow)
12. [API Groups and Responsibilities](#12-api-groups-and-responsibilities)
13. [Algorithms and Their Working](#13-algorithms-and-their-working)
14. [Dataset Requirements and Limitations](#14-dataset-requirements-and-limitations)
15. [OOP Classes and Responsibilities](#15-oop-classes-and-responsibilities)
16. [Security and Privacy Requirements](#16-security-and-privacy-requirements)
17. [Recommended Development Sequence](#17-recommended-development-sequence)
18. [Missing, Conflicting, or Unclear Requirements](#18-missing-conflicting-or-unclear-requirements)

---

## 1. Project Overview and Objectives

### 1.1 Project Identity
- **Full Title:** Smart Civic Issue Management and Predictive Analytics System for Local Governments in Nepal.
- **System Type:** Responsive web application usable on desktop, tablet, and mobile browsers (not a native Android/iOS app in MVP).
- **Pilot Scope:** **Chandragiri Municipality** (Kathmandu District, Bagmati Province, Nepal), designed to support **all official wards** of the municipality (exact official ward list and department mapping require verification before database seed creation — see `DEC-21`). The project is an academic prototype and must **not** claim nationwide coverage or official municipal deployment/endorsement unless formally authorized.
- **Core Purpose:** Provide a centralized digital platform where citizens submit **routine, non-emergency** civic issue reports, authorized municipal staff review and manage those reports through an auditable workflow, and dashboards/algorithms offer **decision support** (never automated final decisions).

### 1.2 Supported Civic Issue Domains
The system handles routine, non-emergency local public-service problems such as:
- Damaged roads and potholes
- Unmanaged garbage and waste
- Blocked drainage and sewage
- Water-supply interruptions and problems
- Broken streetlights
- Public infrastructure/facility problems
- Other local public-service issues

### 1.3 Core Aim
To design, build, and evaluate a responsive web application (React.js + Python FastAPI + MySQL) that enables citizens to report and track civic issues and enables municipal authorities to manage, analyze, and prioritize reports through a structured workflow and selected data-analysis algorithms.

### 1.4 Specific Objectives
Comparing both `agent.md` (Section 2, 10 goals) and SRS v1.1 (Section 2.3, 8 objectives), the combined project objectives are:

1. **Simple Citizen Reporting:** Provide an accessible web interface for submitting civic reports with category, description, ward/area, approximate location, and optional image evidence.
2. **Unique Tracking Reference:** Generate a unique human-readable tracking/reference code for every submitted report.
3. **Private Citizen Tracking:** Allow citizens to view and track only their own reports and safe public status updates (plus optional rate-limited public tracking lookup if approved).
4. **Role-Based Staff Access:** Provide secure backend-enforced role-based access control (RBAC) for citizens, municipal officers, and administrators.
5. **Structured Staff Workflow:** Allow authorized staff to review, verify, request clarification, reject (with reason), categorize, assign, and update reports through valid status transitions.
6. **Preserved History & Auditability:** Maintain append-only status history, assignment history, separate public vs. internal notes, and audit logs for sensitive/admin actions.
7. **Master Data Administration:** Enable Admin users to manage users, roles, wards, departments, and issue categories (preferring soft deactivation over hard deletion).
8. **Database-Backed Analytics:** Deliver ward-, category-, status-, department-, and time-based summaries plus resolution-time indicators sourced strictly from database queries (not hardcoded examples).
9. **Duplicate-Candidate Detection:** Use text similarity (`TF-IDF + Cosine Similarity`) to rank possible duplicate reports for **human officer review** (no automatic merging or rejection).
10. **Priority Decision Support:** Suggest report priority (`LOW`, `MEDIUM`, `HIGH`) using `Random Forest` when reliable labeled data exists, or fall back to a transparent rule-based baseline.
11. **Optional Spatial Hotspot Analysis:** Identify geographic issue clusters using `DBSCAN` only if sufficient valid, privacy-safe coordinates are available.
12. **Privacy, Security & Honest Evaluation:** Protect personal data, enforce authorization on the FastAPI backend, evaluate usability/functionality/security/models honestly, and clearly label any synthetic data.

### 1.5 Expected Academic Outcomes
- A working responsive web application with Citizen, Officer, and Admin views.
- A documented relational MySQL database and FastAPI REST API.
- At least **two meaningful algorithms/decision methods** integrated and honestly evaluated (or a documented approved fallback where data is insufficient).
- A database-backed analytics dashboard using real, authorized, or clearly labeled synthetic data.
- Complete testing evidence, user guide, technical documentation, diagrams, and demonstration package.

---

## 2. Problem Statement and Proposed Solution

### 2.1 Problem Statement
Local governments in Nepal receive routine public-service complaints (roads, garbage, drainage, water, streetlights, public facilities) through fragmented channels such as phone calls, in-person visits, social media, paper forms, and existing digital portals. Because reports are spread across channels:
- **For Citizens:** There is no single, simple, consistent way to submit a civic report, receive a reference code, or follow up on its status.
- **For Municipal Staff:** Reports may arrive incomplete or duplicated across multiple submissions. Staff lack a consolidated view of locations, categories, priorities, workloads, and resolution statuses.
- **For Decision-Making:** Without structured historical records, it is difficult to spot recurring problem areas, measure actual resolution times, identify potential duplicate reports, or plan municipal resources using data.

### 2.2 Proposed Solution
A centralized, **modular-monolith** responsive web system built with:
- **React.js + Vite frontend** (mobile-first, responsive, accessible browser UI).
- **Python FastAPI REST backend** (validation, authentication, RBAC, workflow engine, transactions, analytics orchestration, isolated ML/algorithm modules).
- **MySQL 8+ relational database** (persistent structured storage with foreign keys, constraints, indexes, and append-only history tables).
- **Decision-support algorithms** (TF-IDF + Cosine Similarity for duplicate candidates; Random Forest or rule-based baseline for priority suggestions; optional DBSCAN for geographic hotspots; optional ARIMA only if long, regular historical data exists).

### 2.3 Reference Inspiration and Differentiation
- **Inspiration (SRS v1.1 Section 1.2):** General service patterns from Nepal-focused platforms such as *Nagarik Alert*, *Gunaso*, and *Hello Sarkar* (structured complaint submission, photo/location evidence, tracking codes, routing, follow-up).
- **Non-copying Rule:** The project must **not** copy branding, source code, databases, private data, or exact UI from any existing platform.
- **Academic Differentiation:** Rather than claiming to invent civic reporting, the academic contribution combines a manageable, auditable civic workflow with explainable duplicate-candidate detection, priority decision support, optional spatial hotspot analysis, and honest analytics dashboards.

---

## 3. Project Scope and Limitations

### 3.1 In-Scope (MVP Core)
- Responsive browser application for desktop, tablet, and mobile.
- Three MVP roles: `CITIZEN`, `OFFICER`, `ADMIN`.
- Citizen authentication (registration if enabled — see `DEC-05`, login, logout, current profile).
- Staff login for admin-created/approved accounts (no public self-registration for staff).
- Civic report submission with category, description, ward/area, approximate location/landmark, optional lat/lng, and optional image upload.
- Unique tracking/reference code generation and submission confirmation.
- Citizen view of own reports, status, and permitted public updates.
- Officer scoped dashboard: review, verify, request clarification, reject with reason, assign/reassign, update status through valid transitions, add public updates and internal notes.
- Admin management of users, roles, wards, departments, issue categories, all pilot-area reports, audit records, and pilot-wide analytics.
- Append-only status history and preserved assignment history.
- Database-backed basic dashboard charts and filters (status, ward, category, time, resolution time).
- **Algorithm 1 (Core):** `TF-IDF + Cosine Similarity` duplicate-candidate suggestions for human review.
- **Algorithm 2 (Core or Rule Baseline):** `Random Forest` priority suggestion (if reliable labeled data exists) or transparent rule-based baseline; SRS v1.1 also mentions `DBSCAN` as an alternative second algorithm if coordinates are sufficient (see `DEC-12`).

### 3.2 Optional / Post-MVP Features (Only After MVP Works)
- In-app notifications and/or email notifications (see `DEC-09` regarding status of notifications module).
- `DBSCAN` geographic hotspot analysis and map visualization (if valid coordinates exist).
- `ARIMA` monthly/weekly complaint-volume forecasting (only with sufficient regular historical data).
- Public map of aggregated issue hotspots (privacy-preserving; no exact home locations or identities).
- Public unauthenticated rate-limited tracking-code lookup endpoint.
- Progress photographs and resolution evidence uploads (beyond initial citizen photo).
- CSV export for authorized administrators.
- Bilingual Nepali and English interface (database must remain `utf8mb4` Unicode-ready from day 1).
- Password reset flow (depends on email or approved recovery mechanism).
- Service targets / SLA configuration per category (SRS v1.1 Section 6.5).

### 3.3 Explicitly Out of Scope for MVP
Neither document permits adding the following without explicit approval:
- Native Android or iOS mobile apps, offline sync, or app-store publishing.
- Emergency dispatch, policing, medical triage, or guaranteed urgent intervention.
- Payments, fines, penalties, procurement, contractor payroll, or municipal ERP features.
- Unmoderated public social-media feed or public citizen comment threads.
- Automated integrations with official government systems without formal permission.
- Automatic duplicate merging, deletion, hiding, or complaint rejection by algorithms.
- Automatic final prioritization or denial of service by ML.
- Deep learning / LLM features.
- Real-time IoT sensors or nationwide deployment.
- Microservices, Docker, Redis, MongoDB, PostgreSQL, or cloud ML platforms (unless approved).
- Separate `DEPARTMENT_STAFF` role before the 3-role MVP is stable.

### 3.4 Assumptions
- A pilot municipality/ward (or bounded sample area) will be selected and confirmed.
- Citizens have internet access and a modern web browser to submit reports.
- Municipal staff or project administrators are available to review and update reports.
- A lawful, consented, authorized, or clearly labeled synthetic dataset can be used for development and evaluation.
- External services (e.g., OpenStreetMap tiles, email SMTP), if enabled, are subject to terms, availability, and rate limits.

### 3.5 Constraints
- Limited BCA 8th Semester timeline, team size, and access to verified municipal records.
- ML effectiveness depends strictly on quantity, quality, and representativeness of labeled data.
- Spatial hotspot analysis depends on accurate, privacy-safe coordinates or standardized ward/location fields.
- Connectivity and digital literacy vary, so forms and navigation must remain simple and mobile-friendly.

### 3.6 Known Prototype Limitations (Must Be Disclosed in Final Report)
- Model quality is limited by dataset size, label consistency, and Nepali/English language variation.
- Complaint counts reflect *reporting behavior* and digital access, not strictly true physical issue prevalence.
- Hotspot clusters depend heavily on coordinate accuracy, chosen `eps`/`min_samples`, and time window.
- Submitting a report in this system does **not** guarantee municipal intervention.
- The system is an academic prototype/pilot unless formally adopted by a local government.

---

## 4. User Roles and Permissions

### 4.1 MVP Roles (3 Roles Only)
Both `agent.md` (Section 3) and SRS v1.1 (Section 4 Role Design Note) recommend **exactly three roles** for the first release:

| Role | Account Creation | Main Responsibilities | Access Boundaries |
|---|---|---|---|
| **CITIZEN** | Public self-registration (if enabled — see `DEC-05`) | Register/login; submit civic reports; receive tracking code; view/track own reports; see permitted public updates; provide clarification where workflow permits. | Own private reports only. Cannot assign, verify, change official status, read internal notes, or access staff/admin APIs. |
| **OFFICER** | Admin-created or admin-approved only (no public self-registration) | View reports within authorized ward/department scope; review/verify; request more information; reject with reason; categorize & assign (if permitted); update statuses via valid transitions; add public/internal notes; review duplicate & priority suggestions; view scoped analytics. | Scoped to assigned ward/department (exact scoping rule needs approval — see `DEC-08`). Cannot manage global users, roles, or system config. |
| **ADMIN** | Seeded / privileged creation | Manage users, roles, wards, departments, and categories; view/manage all pilot-area reports; assign/reassign any report; view pilot-wide analytics and audit logs; perform sensitive administrative actions. | Full pilot-area administrative access. All sensitive actions must be logged in `audit_logs`. |

> **Deferred Role — `DEPARTMENT_STAFF`:** Mentioned in SRS v1.1 Section 4 as an optional separate role ("work on assigned reports and submit progress/resolution updates"). Both documents explicitly instruct **deferring** `DEPARTMENT_STAFF` until the 3-role MVP is stable.

### 4.2 Consolidated Permission Matrix

| Action | CITIZEN | OFFICER | ADMIN | Notes / Conflict |
|---|---|---|---|---|
| Register account (public) | Yes *(if enabled)* | No | No | `agent.md` qualifies "if enabled" (`DEC-05`) |
| Sign in / Sign out | Yes | Yes *(admin-created/approved)* | Yes | Inactive users must be blocked |
| View own profile (`/me`) | Yes | Yes | Yes | |
| Submit a civic report | Yes | Optional | Optional | Confirm whether staff can submit (`DEC-15`) |
| View own submitted reports | Yes | Yes *(if allowed to submit)* | Yes *(if allowed to submit)* | |
| Public tracking lookup by code | Optional (rate-limited) | Optional | Optional | Listed in `agent.md` only; safe fields only (`DEC-06`) |
| View all pilot-area reports | No | Assigned scope only | Yes | Define exact Officer scope rule (`DEC-08`) |
| View internal staff notes | **No** | Yes (in scope) | Yes | Never leak in Citizen API responses |
| Review / Verify / Request info | No | Yes (in scope) | Yes | |
| Reject report (with reason) | No | Yes (in scope) | Yes | Rejection reason is mandatory |
| Mark/review duplicate candidates | No | Yes (in scope) | Yes | Human decision only; never auto-merge |
| Assign/reassign department or officer | No | If permitted | Yes | Confirm Officer assignment right (`DEC-15`) |
| Update official status | No | Yes (in scope) | Yes | Via approved transition map only |
| Set/override official priority | No | Yes (in scope) | Yes | Separate from model suggestion |
| Manage categories / wards / departments | No | No | Yes | Prefer soft deactivation |
| Manage users and roles | No | No | Yes | No public staff self-registration |
| View aggregate analytics | Optional public summary | Assigned scope | All pilot area | Confirm public summary (`DEC-15`) |
| View audit logs | No | No | Yes | |
| Export aggregate CSV (optional) | No | No | Yes *(optional)* | Post-MVP |

### 4.3 Mandatory Backend Authorization Rules
- **Backend Enforcement Only:** Every protected endpoint must verify authentication, role, ownership, and scope on FastAPI. Hiding a React button is **not** security.
- **Zero Trust in Client Claims:** Never trust `user_id`, `role`, `ward_id`, or ownership fields sent by the browser without server-side verification.
- **Data Isolation:** Citizens cannot read other citizens' private reports; Officers cannot read reports outside their authorized scope; analytics filters must never leak out-of-scope records.
- **Note Separation:** Internal notes must **never** appear in citizen-facing API payloads.
- **Soft Deactivation:** Deactivate accounts (`is_active = False`) rather than deleting users referenced by historical records. Inactive users must not be able to log in.

---

## 5. Functional Requirements

### 5.1 Master Functional Requirements Table (SRS FR-01 to FR-15 Mapped to `agent.md`)

| ID | Feature | Requirement Description | Source Alignment |
|---|---|---|---|
| **FR-01** | Authentication | Registered users can sign in and sign out securely; passwords hashed; optional citizen registration if enabled; admin-controlled staff accounts; deactivate accounts. | SRS 5, `agent.md` 4 |
| **FR-02** | Role Authorization | Backend restricts pages and API actions strictly by authenticated user's role, ownership, and assigned scope. | SRS 5, `agent.md` 3 |
| **FR-03** | Submit Report | Authenticated citizen submits report with category, description (and title — see `DEC-03`), ward/area, approximate location/landmark, optional lat/lng, and optional image. | SRS 5, `agent.md` 4 |
| **FR-04** | Server-Side Validation | Validate required fields, string lengths, coordinate ranges, allowed status transitions, file extensions/MIME/content/size, and path IDs on FastAPI. | SRS 5, `agent.md` 4 |
| **FR-05** | Reference / Tracking Code | Generate a unique, human-readable, non-guessable public tracking/reference code for each report and display confirmation. | SRS 5, `agent.md` 4 *(See `DEC-04` on format conflict)* |
| **FR-06** | Track Report | Citizen lists and views details, status, and permitted public history/updates of their own reports. Optional rate-limited public lookup by code (safe fields only). | SRS 5, `agent.md` 4 |
| **FR-07** | Officer Review | Officer views/filters scoped queue; reviews evidence; verifies report; requests clarification from citizen; or rejects with mandatory reason. | SRS 5, `agent.md` 4 |
| **FR-08** | Assignment | Authorized officer/admin assigns or reassigns a report to a department and/or responsible officer while preserving full assignment history. | SRS 5, `agent.md` 4–5 |
| **FR-09** | Status Updates | Authorized staff transition report status through approved rules, adding public updates and/or internal notes; each change appends a status-history row transactionally. | SRS 5, `agent.md` 5 |
| **FR-10** | Duplicate Suggestions | System computes text-similarity candidates (`TF-IDF + Cosine`) and displays ranked candidates with scores for staff review. Staff confirm/dismiss; no auto-merge/delete. | SRS 5, `agent.md` 9.1 |
| **FR-11** | Priority Support | System shows model-generated (or rule-based baseline) priority suggestion (`LOW`/`MEDIUM`/`HIGH`) with confidence/limitations; staff set final official priority. | SRS 5, `agent.md` 9.2 |
| **FR-12** | Analytics | Authorized users view database-backed aggregate counts, trends, and resolution-time summaries filtered by date, category, ward, department, and status. | SRS 5, `agent.md` 4 |
| **FR-13** | Audit History | System records who changed report status, assignments, duplicate decisions, or sensitive admin/config items and when. | SRS 5, `agent.md` 5–6 |
| **FR-14** | Notifications *(Optional)* | Create in-app notifications (and optional email if configured) for important status changes without exposing private data. Core workflows must work if email fails. | SRS 5 & 6.7, `agent.md` 4 (`DEC-09`) |
| **FR-15** | Administration | Admin manages users (activate/deactivate/roles), wards, departments, issue categories, all pilot reports, analytics, and audit logs. | SRS 5, `agent.md` 4 |

### 5.2 Core Report Fields Summary
| Field | Required? | Notes & Source Differences |
|---|---|---|
| Unique tracking/reference code | System-generated | `tracking_code` (`agent.md`) vs `reference_code` (SRS). Must be unique and non-guessable per SRS FR-05. |
| Title | **Conflict** | Required in `agent.md` Section 4 & 6; omitted in SRS Section 5.1 & 10.5 (`DEC-03`). |
| Description | Yes | Min/max lengths not yet defined (`DEC-16`). |
| Category | Yes | Selected from active `issue_categories`. |
| Ward / area | **Partial conflict** | `NOT NULL` in SRS v1.1; nullable in `agent.md` Section 6 (`DEC-03`). |
| Address / landmark text | Optional/Recommended | Allow approximate landmark; do not force exact home address. |
| Latitude / Longitude | Optional (Recommended) | `DECIMAL(9,6)`, range-validated; optional so citizens aren't blocked. |
| Image attachment(s) | Optional | Validate type, actual content, size; rename stored file; strip EXIF if practical. |
| Reporter reference | System-generated | Linked to authenticated user; nullable *only* if guest flow is approved (`DEC-05`). |
| Status | System-generated | Initial status `SUBMITTED` (SRS also mentions "such as `SUBMITTED` or `RECEIVED`"). |
| Priority | System / Staff | `LOW`, `MEDIUM`, `HIGH` only (no `CRITICAL`). Separate model suggestion from official priority. |
| Timestamps | System-generated | Stored in UTC; displayed in Nepal local time (`UTC+05:45`). |

---

## 6. Non-Functional Requirements

Based on SRS v1.1 Section 15 and `agent.md` Section 12:

| Category | Requirement |
|---|---|
| **Usability** | First-time citizens can understand and complete report submission without technical help; clear labels, simple language, inline validation, helpful error states. |
| **Responsiveness** | Core screens work smoothly across common mobile, tablet, and desktop browser widths (mobile-first design). |
| **Performance** | Paginate all list endpoints; index frequently queried/filtered columns; avoid loading all records into the browser. |
| **Reliability** | Handle API failures gracefully and preserve user-entered form data where practical. **Core reporting must continue to work if ML models, maps, or email fail.** |
| **Security** | Backend RBAC, modern password hashing (Argon2 or bcrypt), server-side validation, parameterized ORM queries, safe file handling, rate limiting, HTTPS in deployment, secrets via `.env` only. |
| **Maintainability** | Clear separation of concerns: reusable React components/services; thin FastAPI routes, business logic in services, Pydantic schemas, SQLAlchemy models, isolated algorithm classes. Document setup and `.env.example`. |
| **Scalability** | Modular monolith with cleanly separated React, FastAPI, and MySQL layers so deployment capacity can scale later without premature microservices. |
| **Accessibility** | Proper form labels, keyboard navigation, visible focus states, sufficient color contrast, and **never rely on color alone** for status (use text labels + icons). |
| **Data Integrity** | MySQL InnoDB with foreign keys (`RESTRICT` for history), unique constraints, `NOT NULL` discipline, database transactions for multi-table writes, append-only status & assignment history. |
| **Compatibility** | Works on current major desktop and mobile web browsers. |
| **Auditability** | Every status change, assignment/reassignment, duplicate review, and sensitive admin action records actor, action, and UTC timestamp. |
| **Localization Readiness** | Database (`utf8mb4`) and API/UI strings ready for future English/Nepali labels, even if MVP UI is English-only. |

---

## 7. MVP Features and Optional Features

| Feature | Classification | Notes / Agreement Between Docs |
|---|---|---|
| Citizen registration & login | MVP *(check)* | SRS: MVP. `agent.md`: "if enabled" (`DEC-05`). |
| Staff login (admin-created/approved) | **MVP** | Both docs agree; no public staff registration. |
| Submit civic report + tracking code | **MVP** | Both docs agree. |
| Citizen optional photo upload | **MVP** | Optional field; requires safe validation/storage if enabled. |
| Approximate location / landmark text | **MVP** | Both docs agree. |
| Interactive map pin picker (Leaflet + OSM) | **MVP / Conditional** | SRS 3.1 includes map point in MVP; `agent.md` says "if map functionality is implemented" (`DEC-11`). |
| Citizen "My Reports" & status timeline | **MVP** | Both docs agree (public updates only). |
| Public unauthenticated tracking lookup | **Optional** | Mentioned in `agent.md` only; must be rate-limited & privacy-safe (`DEC-06`). |
| Officer queue, review, verify, request info, reject | **MVP** | Both docs agree. |
| Officer assign/reassign + assignment history | **MVP** | Both docs agree. |
| Separate public vs internal notes | **MVP** | Both docs agree. |
| Admin CRUD (users, roles, wards, departments, categories) | **MVP** | Both docs agree (soft deactivation). |
| Audit logs for privileged actions | **MVP** | Both docs agree. |
| Database-backed analytics charts & filters | **MVP** | Both docs agree (status, ward, category, time, resolution time). |
| TF-IDF + Cosine duplicate-candidate detection | **MVP (Algorithm 1)** | Both docs agree; human review only. |
| Random Forest priority suggestion *(or rule baseline)* | **MVP (Algorithm 2)** | Both docs agree: RF only if reliable labels exist; otherwise rule-based baseline. |
| DBSCAN geographic hotspot clustering | **Optional / Candidate** | SRS 3.1 calls it an alternative 2nd algorithm, 11.5 calls it "Recommended extension"; `agent.md` marks it optional (`DEC-12`). |
| In-app notifications | **Optional / Check** | SRS 6.7 & `agent.md` 4 mark optional, yet both include `notifications` table (`DEC-09`). |
| Email notifications | **Optional (Post-MVP)** | Both docs agree; core workflow must work without email. |
| Progress / resolution photo evidence | **Optional (Post-MVP)** | SRS 3.2 explicitly lists as post-MVP. |
| Public aggregated hotspot map | **Optional (Post-MVP)** | Both docs agree; privacy-aggregated only. |
| CSV export for Admin | **Optional (Post-MVP)** | SRS 3.2 explicitly lists as post-MVP. |
| Bilingual UI (Nepali + English) | **Optional (Post-MVP)** | SRS 3.2 explicitly lists as post-MVP (`utf8mb4` ready now). |
| ARIMA time-series forecasting | **Optional (Post-MVP)** | Both docs forbid forcing ARIMA without sufficient regular historical data. |
| Password reset flow | **Optional** | SRS 6.1: "if time permits". |
| Category SLA / service targets | **Optional** | SRS 6.5: "if approved". |
| `DEPARTMENT_STAFF` role | **Deferred** | Both docs defer until 3-role MVP is stable. |

---

## 8. System Modules

Combined from SRS v1.1 Section 6 and `agent.md` Section 7:

1. **Authentication & Account Module**
   - Registration (if enabled), login, logout/session invalidation, current-user profile, password hashing, RBAC & scope checks, account activation/deactivation, optional password reset.
2. **Citizen Module**
   - Minimal profile, report submission form (category, description, ward/area, approximate location/map pin, optional image), confirmation with tracking code, My Reports list, report detail & public status timeline, permitted clarification replies, optional duplicate preview / notifications.
3. **Civic Issue Management (Core Workflow) Module**
   - Report validation & persistence, tracking code generation, media metadata & safe file storage, category/ward/department/officer assignment, status transition enforcement, append-only status & assignment history, duplicate link management (without deleting originals), reopen/closure rules.
4. **Officer Module**
   - Scoped assigned/unassigned queue, filtering (status, category, ward, date, suggested priority), report review screen, duplicate-candidate review, priority suggestion review/override, assignment (if permitted), status updates with public/internal notes.
5. **Administration Module**
   - Manage users & role assignments, wards, departments, issue categories (and optional SLA metadata), view/manage all pilot reports, inspect audit logs, access pilot-wide analytics, optional CSV export.
6. **Analytics & Prediction Module**
   - Database-backed aggregates (counts by category, ward, month, status; resolution-time median & distribution; pending workload; duplicate counts), TF-IDF duplicate detection, Random Forest or rule-based priority suggestion, optional DBSCAN hotspot clustering, optional ARIMA forecasting.
7. **Notification Module *(Optional)***
   - In-app notification records for key events, optional email delivery when configured, privacy-safe message text (no private details), delivery status & retry tracking (if email is implemented).

---

## 9. System Architecture

### 9.1 Architectural Style
**Modular Monolith with Separated Frontend & Backend** (no microservices):
- **Client Browser (Desktop / Tablet / Mobile):** Loads the built React.js + Vite SPA.
- **API Communication:** HTTPS (in deployment) REST JSON API under `/api/v1`; `multipart/form-data` for image uploads; CORS configured for development.
- **Backend (Python 3.11+ / FastAPI):** Thin route handlers (`APIRouter`), Pydantic validation/serialization schemas, authentication/RBAC dependencies, business-logic services, SQLAlchemy ORM models & transactions, and isolated Python analytics/ML classes.
- **Database (MySQL 8+):** InnoDB, `utf8mb4`, migrations managed via **Alembic** (see note below on `agent.md` legacy wording).
- **Local/Protected File Storage:** Uploaded images saved outside executable web roots with renamed server-side filenames; metadata stored in MySQL.

```mermaid
flowchart TD
    User["Citizen / Officer / Admin (Desktop or Mobile Browser)"]
    React["React.js + Vite SPA (React Router, Axios, Charts, Optional Leaflet)"]
    API["FastAPI REST API (/api/v1) - Routers, Auth/RBAC, Pydantic Schemas"]
    Services["Service Layer - Auth, Issue, Assignment, StatusWorkflow, Audit, Analytics, Notification"]
    Algo["Isolated Algorithm Layer - DuplicateDetector, PriorityPredictor, Optional HotspotAnalyzer / Forecast"]
    DB[("MySQL 8+ (InnoDB, utf8mb4) via SQLAlchemy + Alembic")]
    Files[("Protected File Storage (Uploaded Evidence Images)")]

    User --> React
    React -->|"JSON / multipart REST"| API
    API --> Services
    Services --> DB
    Services --> Files
    Services -->|"Validated data only (no request/DB session)"| Algo
```

### 9.2 Backend Layer Responsibilities (Approved FastAPI Architecture — `DEC-01`)
> **Approved Replacement of Legacy Flask/WSGI Wording (`DEC-01` — APPROVED 2026-12-21):**  
> `agent.md` and SRS v1.1 contain minor leftover Flask/WSGI references. All of the following are officially flagged for replacement with standard FastAPI/ASGI equivalents *(without modifying the original `agent.md` or SRS PDF)*:
> - `FastAPI Blueprints` (`agent.md` line 236) → **FastAPI `APIRouter`**
> - `FastAPI-Migrate` (`agent.md` lines 27, 163) → **Alembic**
> - `extensions.py: FastAPI extension setup` (`agent.md` line 244) → **`app/db/database.py` + `app/db/dependencies.py`**
> - `backend/instance/` (`agent.md` line 279) → **removed / replaced by environment variables (`.env`) and dedicated upload storage**
> - `production WSGI server` (SRS v1.1 p.11) → **ASGI server (Uvicorn for development; Uvicorn / Gunicorn with Uvicorn workers for production)**
> - Note: `agent.md` line 34 also references an older pre-v1.1 Jinja/Bootstrap note; the active approved frontend is **React.js + Vite + JavaScript + Tailwind CSS + Axios + Recharts** (`DEC-02`).

| Layer | Responsibility |
|---|---|
| `routes/` (FastAPI `APIRouter`) | HTTP parsing, URL/method definitions, auth dependency injection, response formatting. Keep routes thin. |
| `schemas/` (Pydantic) | Request validation and controlled response serialization (never expose raw ORM objects). |
| `services/` | Core business rules, workflow transition map, transactions, assignment, audit logging, analytics orchestration. |
| `repositories/` *(SRS v1.1)* | Optional dedicated DB query layer (not in `agent.md` — see `DEC-13`). |
| `models/` (SQLAlchemy) | Database entities, relationships, constraints, indexes. |
| `algorithms/` (or `ml/`) | Pure Python classes independent of FastAPI requests & DB sessions (`DEC-13`). |
| `utils/` | Password hashing, tokens/sessions, upload validation/storage, tracking-code generation. |
| `config.py` | Environment variable configuration (never hardcode secrets). |
| `migrations/` | Alembic schema migrations. |
| `tests/` | Unit, API, integration, and authorization/permission tests (`pytest`). |

### 9.3 Repository Layout Notes (Differences Flagged)
- `agent.md` proposes `docs/{requirements,diagrams,api,decisions}/`, `database/{schema,seed}/`, `backend/app/{models,routes,services,schemas,algorithms,utils}/`, `backend/{migrations,tests,scripts,ml_data,model_artifacts,instance}/`, `frontend/src/{api,assets,components,features,layouts,pages,routes,hooks,context,utils}/`.
- SRS v1.1 proposes `docs/{requirements,diagrams,api,user-guide}/`, `database/{schema.sql,seed.sql,erd}/`, `backend/app/{models,routes,schemas,services,repositories,ml,middleware,utils}/`, `frontend/src/{assets,components,layouts,pages/{public,citizen,officer,admin},routes,context,hooks,services,utils}/`.
- **Current actual root:** Contains `agent.md`, `Smart_Civic_Issue_Management_SRS.pdf.pdf`, and now `docs/project-analysis/PROJECT_ANALYSIS.md`. Note that `agent.md` expects the SRS PDF inside `docs/requirements/` (`DEC-25`).
- Do **not** scaffold all folders at once; create folders only as each approved phase begins.

---

## 10. Database Entities and Relationships

### 10.1 Core Database Standards
- Engine & charset: **MySQL 8+**, **InnoDB**, **`utf8mb4`** (supports English & Nepali Unicode).
- ORM & migrations: SQLAlchemy + Alembic (`DEC-01`, `DEC-02`). All schema changes via migrations.
- Timestamps: Store in **UTC**; convert to Nepal local time (`UTC+05:45`) in UI.
- Coordinates: `DECIMAL(9,6)` with range validation (`latitude` ∈ `[-90, 90]`, `longitude` ∈ `[-180, 180]`, or Nepal-specific bounds — see `DEC-16`).
- Keys & Integrity: Consistent `INT` or `BIGINT` primary keys; foreign keys with `ON DELETE RESTRICT` for important historical records; `NOT NULL` for required columns; unique constraints; deliberate indexes.
- Soft deactivation: Use `is_active` for users, categories, wards, and departments.
- Security: Parameterized ORM queries only; no payment/money tables needed.
- Attachment files: Store file **metadata** in MySQL, actual bytes on protected filesystem storage (not large BLOBs).

### 10.2 Entity Comparison (`agent.md` 14 Tables vs. SRS v1.1 11 Tables)

| # | `agent.md` Table Name | SRS v1.1 Table Name | Key Purpose | Key Schema Differences to Approve (`DEC-03`) |
|---|---|---|---|---|
| 1 | `roles` | *(not a table — `role VARCHAR(20)` on `users`)* | Role lookup (`CITIZEN`, `OFFICER`, `ADMIN`) | Normalized lookup table vs inline column/enum. |
| 2 | `users` | `users` | Citizen, officer, and admin accounts | `agent.md`: `role_id` FK. SRS: `role` string + nullable `department_id`. Neither defines `officer` **ward** scoping table! (`DEC-08`). |
| 3 | `wards` | `wards` | Pilot-area wards | `agent.md`: optional boundary data. SRS: `municipality_name` + `UNIQUE(municipality_name, ward_number)`. |
| 4 | `departments` | `departments` | Municipal responsible units | `agent.md`: optional `contact_email`. SRS: `description`. |
| 5 | `issue_categories` | `issue_categories` | Configurable report categories | Both include unique `name`, `description`, nullable `default_department_id`, `is_active`. |
| 6 | `issues` | `civic_reports` | Main civic issue reports | Table name differs; `tracking_code` vs `reference_code`; `title` present only in `agent.md`; `address_text` vs `location_text`; `ward_id` nullable vs `NOT NULL`; `priority_label` vs separate `official_priority` + `model_priority`; `resolved_at` in SRS. |
| 7 | `issue_media` | `report_attachments` | Uploaded evidence metadata | Table name differs; `stored_filename`/`safe_original_filename`/`uploaded_by` (`agent.md`) vs `storage_key`/`original_filename` (SRS). |
| 8 | `assignments` | `report_assignments` | Assignment/reassignment history | Table name differs; both track report, department, optional officer, assigning user, `assigned_at`, `ended_at`, note. |
| 9 | `issue_status_history` | `report_status_history` | Append-only status timeline | Table name differs; both track report, actor, `old_status`, `new_status`, `public_note`, `internal_note`, `changed_at`. |
| 10 | `issue_comments` | *(not a separate table)* | Public clarifications & `INTERNAL` notes | `agent.md` defines `issue_comments` with visibility (`PUBLIC`/`INTERNAL`); SRS only stores notes inside `report_status_history`. |
| 11 | `notifications` | `notifications` | Notification queue / in-app alerts | `read_at` timestamp (`agent.md`) vs `is_read` boolean (SRS). Email delivery/retry state (SRS 6.7) not in sample table. |
| 12 | `duplicate_candidates` | `report_duplicates` | Potential duplicate pairs & officer review | Table name differs; `agent.md` defines `PENDING`, `CONFIRMED_DUPLICATE`, `NOT_DUPLICATE` and prevents self/unordered repeat pairs. |
| 13 | `model_prediction_logs` | *(not a separate table)* | ML output, model version, confidence audit | Only in `agent.md`; SRS stores `model_priority` directly on `civic_reports`. |
| 14 | `audit_logs` | `audit_logs` | Sensitive/admin action audit trail | `actor` + optional `ip_hash` (`agent.md`) vs `actor_user_id` + `metadata_json` (SRS). |

### 10.3 Conceptual Entity-Relationship Diagram

```mermaid
erDiagram
    ROLES ||--o{ USERS : "assigns (if lookup table approved)"
    DEPARTMENTS ||--o{ USERS : "optional staff link"
    DEPARTMENTS ||--o{ ISSUE_CATEGORIES : "default department"
    USERS ||--o{ ISSUES : "reports (reporter_id)"
    ISSUE_CATEGORIES ||--o{ ISSUES : "categorizes"
    WARDS ||--o{ ISSUES : "locates"
    ISSUES ||--o{ ISSUE_MEDIA : "has evidence"
    ISSUES ||--o{ ASSIGNMENTS : "tracks assignment history"
    DEPARTMENTS ||--o{ ASSIGNMENTS : "assigned department"
    USERS ||--o{ ASSIGNMENTS : "officer / assigner"
    ISSUES ||--o{ ISSUE_STATUS_HISTORY : "append-only timeline"
    USERS ||--o{ ISSUE_STATUS_HISTORY : "changed_by"
    ISSUES ||--o{ ISSUE_COMMENTS : "public/internal notes (agent.md)"
    USERS ||--o{ ISSUE_COMMENTS : "authors"
    ISSUES ||--o{ DUPLICATE_CANDIDATES : "source / candidate"
    USERS ||--o{ DUPLICATE_CANDIDATES : "reviewed_by"
    ISSUES ||--o{ MODEL_PREDICTION_LOGS : "prediction audit (agent.md)"
    USERS ||--o{ NOTIFICATIONS : "receives"
    ISSUES ||--o{ NOTIFICATIONS : "optional link"
    USERS ||--o{ AUDIT_LOGS : "actor (nullable)"
```

*(Note: Exact final table names, column names, and inclusion of `roles`, `issue_comments`, and `model_prediction_logs` depend on approval of `DEC-03`.)*

### 10.4 Suggested Enums & Indexes
- **Roles:** `CITIZEN`, `OFFICER`, `ADMIN` (MVP).
- **Priority:** `LOW`, `MEDIUM`, `HIGH` (no `CRITICAL` without approved policy).
- **Duplicate review status:** `PENDING`, `CONFIRMED_DUPLICATE`, `NOT_DUPLICATE`.
- **Comment visibility:** `PUBLIC`, `INTERNAL`.
- **Key unique constraints:** `users.email`, `roles.name`, `issue_categories.name`, `issues.tracking_code`/`reference_code`, `(municipality_name, ward_number)` (if SRS structure adopted), and unique unordered pair constraint for duplicate candidates (prevent self-pairs `issue_id == candidate_id`).
- **Key indexes:** `issues(status, created_at)`, `issues(ward_id, category_id)`, `issues(category_id, created_at)`, `issues(reporter_id)`, `assignments(assigned_user_id, ended_at)`, `issue_status_history(issue_id, changed_at)`.

---

## 11. Civic Report Status Workflow

### 11.1 Proposed Statuses (Conflict Flagged: 11 vs. 10)

| Status | Meaning | Suggested Next States (SRS v1.1 Sec 5.2) | In `agent.md`? | In SRS v1.1 Table? |
|---|---|---|---|---|
| `SUBMITTED` | Citizen submitted the report (initial state; SRS also mentions `RECEIVED` as an alternative). | `UNDER_REVIEW`, `REJECTED` | Yes | Yes |
| `UNDER_REVIEW` | Officer is reviewing report details and evidence. | `ASSIGNED`, `NEEDS_INFORMATION`, `REJECTED` *(+ `VERIFIED` if adopted)* | Yes | Yes |
| `NEEDS_INFORMATION` | More details requested from citizen. | `UNDER_REVIEW` | Yes | Yes |
| **`VERIFIED`** | Officer verified report validity before assignment. | **Not defined in SRS table!** | **Yes** | **No** (`DEC-07`) |
| `ASSIGNED` | Assigned to a department/officer. | `IN_PROGRESS`, `ON_HOLD` | Yes | Yes |
| `IN_PROGRESS` | Work/inspection is underway. | `RESOLVED`, `ON_HOLD` | Yes | Yes |
| `ON_HOLD` | Temporarily paused (with reason). | `ASSIGNED`, `IN_PROGRESS` | Yes | Yes |
| `RESOLVED` | Staff state that the issue has been addressed. | `CLOSED`, `REOPENED` | Yes | Yes |
| `CLOSED` | Report completed and closed. | `REOPENED` *(authorized only)* | Yes | Yes |
| `REJECTED` | Invalid, outside scope, or unsupported (reason required). | No normal transition *(admin review if needed)* | Yes | Yes |
| `REOPENED` | Previously resolved/closed issue needs follow-up. | `ASSIGNED`, `IN_PROGRESS` | Yes | Yes |

### 11.2 Visual Workflow (SRS v1.1 Baseline + Unresolved `VERIFIED` State)

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED
    SUBMITTED --> UNDER_REVIEW
    SUBMITTED --> REJECTED : "reason required"
    UNDER_REVIEW --> NEEDS_INFORMATION
    NEEDS_INFORMATION --> UNDER_REVIEW : "citizen reply / officer review"
    UNDER_REVIEW --> VERIFIED : "ONLY if VERIFIED approved (DEC-07)"
    VERIFIED --> ASSIGNED : "if VERIFIED approved"
    UNDER_REVIEW --> ASSIGNED : "SRS direct path"
    UNDER_REVIEW --> REJECTED : "reason required"
    ASSIGNED --> IN_PROGRESS
    ASSIGNED --> ON_HOLD : "reason required?"
    IN_PROGRESS --> ON_HOLD : "reason required?"
    ON_HOLD --> ASSIGNED
    ON_HOLD --> IN_PROGRESS
    IN_PROGRESS --> RESOLVED
    RESOLVED --> CLOSED
    RESOLVED --> REOPENED : "who can reopen?"
    CLOSED --> REOPENED : "authorized only"
    REOPENED --> ASSIGNED
    REOPENED --> IN_PROGRESS
```

### 11.3 Mandatory Workflow & Business Rules
1. Implement an **explicit transition map** in a backend service (`StatusWorkflowService`). Reject all invalid transitions (e.g., HTTP `409 Conflict` or `400`).
2. Never accept arbitrary status strings from the frontend.
3. Every status change **must** insert a new append-only row in status history **within the same database transaction** as the report update.
4. Never overwrite the only record of a previous status.
5. Every assignment/reassignment **must** preserve assignment history (set `ended_at` on prior row, insert new row) inside a transaction.
6. **Rejection requires a written reason.** (Confirm whether `ON_HOLD` and `REOPENED` also require reasons — `DEC-07`.)
7. Public updates and internal notes are stored and serialized strictly separately.
8. Duplicate suggestions **never** automatically merge, delete, hide, or reject reports.

---

## 12. API Groups and Responsibilities

### 12.1 General REST Conventions (Both Docs Agree)
- **Base prefix:** `/api/v1`
- **Format:** JSON (except `multipart/form-data` for file uploads).
- **HTTP methods:** `GET`, `POST`, `PATCH`; use `DELETE` only when genuinely safe and approved.
- **Consistent response envelope (SRS v1.1 Sec 9.3):** `{ "success": true/false, "message": "...", "data": ... }` (confirm exact error schema with stable machine-readable error codes during API design).
- **Standard status codes:** `200`, `201`, `400`, `401`, `403`, `404`, `409` (conflict/invalid transition), `413` (file too large), `415` (unsupported media type), `500` (safe generic error, no stack traces).
- **Pagination:** All list endpoints must be paginated.

### 12.2 Endpoint Comparison by Group (`agent.md` vs. SRS v1.1 — Naming Conflict Flagged `DEC-10`)

| Group | Purpose | `agent.md` Path Proposal | SRS v1.1 Path Proposal |
|---|---|---|---|
| **Auth** | Citizen register *(if enabled)* | `POST /api/v1/auth/register` | `POST /api/v1/auth/register` |
| | Login | `POST /api/v1/auth/login` | `POST /api/v1/auth/login` |
| | Logout / revoke | `POST /api/v1/auth/logout` | `POST /api/v1/auth/logout` |
| | Current user profile | `GET /api/v1/auth/me` | `GET /api/v1/users/me` |
| **Reference Data** | List active categories | *(not explicitly listed)* | `GET /api/v1/categories` |
| | List configured wards | *(not explicitly listed)* | `GET /api/v1/wards` |
| **Citizen / Reports** | Create report | `POST /api/v1/issues` | `POST /api/v1/reports` |
| | List current citizen's reports | `GET /api/v1/issues/mine` | `GET /api/v1/reports/mine` |
| | Scoped report detail | `GET /api/v1/issues/{id}` | `GET /api/v1/reports/{id}` |
| | Optional public tracking lookup | `GET /api/v1/track/{tracking_code}` | *(not listed)* |
| | Upload evidence image | `POST /api/v1/issues/{id}/media` | *(not listed)* |
| | Add public/internal comment | `POST /api/v1/issues/{id}/comments` | *(not listed)* |
| **Officer / Staff** | Scoped officer queue | `GET /api/v1/staff/issues` | `GET /api/v1/officer/reports` |
| | Verify report | `PATCH /api/v1/staff/issues/{id}/verify` | *(via `/status`)* |
| | Assign / reassign | `POST /api/v1/staff/issues/{id}/assign` | `PATCH /api/v1/reports/{id}/assignment` |
| | Update status | `PATCH /api/v1/staff/issues/{id}/status` | `PATCH /api/v1/reports/{id}/status` |
| | Similar/duplicate candidates | *(optional, path TBD)* | `GET /api/v1/reports/{id}/similar` |
| | Record duplicate decision | *(optional, path TBD)* | `POST /api/v1/reports/{id}/duplicate-review` |
| **Admin** | Manage users/roles | *(Admin-only, paths TBD)* | `GET /api/v1/admin/users`, `PATCH /api/v1/admin/users/{id}` |
| | Manage wards/depts/categories | *(Admin-only, paths TBD)* | *(needed, paths TBD)* |
| | View audit logs | *(Admin-only, paths TBD)* | `GET /api/v1/admin/audit-logs` |
| **Analytics** | Aggregate summary | `GET /api/v1/analytics/summary` | `GET /api/v1/analytics/summary` |
| | Ward / category / trend breakdown | `GET /api/v1/analytics/wards` | `GET /api/v1/analytics/trends` |
| | Spatial hotspots *(optional)* | *(optional)* | `GET /api/v1/analytics/hotspots` |

> Also required in FastAPI foundation (SRS Phase 4): a health-check endpoint (e.g., `GET /api/v1/health` or `/health`). Final API contract must be frozen in `docs/api/` before frontend integration.

---

## 13. Algorithms and Their Working

> **Core Principle:** All algorithm classes must be **independent** of FastAPI request objects and SQLAlchemy database sessions. Pass validated data in, return structured outputs. **ML/algorithm failure must never block citizen report submission.** All outputs are **decision-support only** — a human officer makes final decisions.

### 13.1 Algorithm 1 (Core): TF-IDF + Cosine Similarity — Duplicate-Candidate Detection
- **Purpose:** Rank existing reports whose descriptions are textually similar to a new report so staff can check for possible duplicate incidents.
- **Working Steps:**
  1. Collect new report text and candidate reports (optionally filtered by same/nearby ward, category, and recent time window to reduce noise).
  2. Normalize text (trim whitespace, lowercase where appropriate, remove obvious noise, handle Nepali/English carefully).
  3. Convert descriptions into **TF-IDF** vectors (gives higher weight to informative, less common words).
  4. Compute **Cosine Similarity** between the new report vector and candidate vectors (measures angle similarity, range `0` to `1`).
  5. Filter above a validation-chosen threshold and rank top candidates.
  6. Present candidates and scores to authorized officers; officer marks `CONFIRMED_DUPLICATE` or `NOT_DUPLICATE`. Original reports are **always preserved** and audited.
- **Evaluation:** Manually labeled test set of duplicate / not-duplicate pairs; measure precision, recall, F1 (or precision@k) across thresholds; inspect false positives and false negatives.
- **Limitations:** TF-IDF is purely *lexical* — it may miss paraphrases, synonyms (e.g., "garbage" vs "waste"), spelling errors, Romanized Nepali transliteration, and mixed Nepali/English text. A high score is **not** proof of duplication.

### 13.2 Algorithm 2 (Core or Rule Baseline): Random Forest Classifier — Priority Suggestion
- **Purpose:** Suggest `LOW`, `MEDIUM`, or `HIGH` priority to assist staff triage.
- **Allowed Features (no data leakage, no personal identity attributes):** Issue category (encoded), reported severity/impact rubric (if defined), duration/date, reliably collected affected-person/facility context, ward/service context, explicit safety/access blockage indicator.
- **Working Steps:**
  1. Obtain staff-reviewed priority labels (or clearly labeled academic/rule-based dataset with honest limitations).
  2. Clean missing/duplicate/inconsistent records; check class imbalance.
  3. Split into train/test sets (stratified where appropriate) *before* fitting preprocessors to prevent leakage.
  4. Encode categorical features and train `RandomForestClassifier` (ensemble of decision trees).
  5. Evaluate on held-out test set against a simple baseline (e.g., most frequent class).
  6. Save preprocessing pipeline and trained model together with version metadata.
  7. Log prediction, model version, optional confidence/probability, and safe feature summary; show advisory label with manual override.
- **Fallback Rule:** If trustworthy labeled data is unavailable, implement a **transparent, documented rule-based baseline** and state Random Forest as future work. **Never fabricate labels or accuracy.**
- **Evaluation:** Confusion matrix, per-class precision/recall/F1, macro-F1, balanced accuracy, baseline comparison, test-set size.

### 13.3 Algorithm 3 (Optional / Recommended Extension): DBSCAN — Geographic Hotspot Analysis
- **Purpose:** Group geographically close reports into dense clusters without pre-specifying cluster count, labeling isolated points as noise (`-1`).
- **Precondition:** Meaningful number of reports with valid, privacy-safe latitude/longitude coordinates.
- **Working Steps:** Filter valid coordinates by category/time window → convert lat/lng to radians and use **haversine** distance metric → tune `eps` (neighborhood distance) and `min_samples` → run `DBSCAN` → summarize clusters by approximate center, count, categories, time window, noise share → display aggregated clusters only on authorized maps (never exact household pins on public maps).
- **Evaluation:** Cluster count, noise share, cluster sizes, visual map inspection, and domain/supervisor review. (Note: dense clusters can reflect higher smartphone access/reporting behavior rather than worse infrastructure.)

### 13.4 Algorithm 4 (Optional Post-MVP): ARIMA — Complaint-Volume Forecasting
- **Purpose:** Forecast expected weekly/monthly complaint counts with uncertainty intervals.
- **Precondition:** Sufficiently long, consistently recorded, regular time series.
- **Working Steps:** Aggregate counts by week/month, fill missing periods → inspect trend & seasonality → fit candidate ARIMA orders on training window → evaluate against a **naive baseline** using a **time-ordered holdout** (never random shuffle) → report MAE/RMSE and uncertainty intervals.
- **Rule:** Do **not** force ARIMA into a small or irregular dataset just to increase algorithm count.

### 13.5 Summary Table

| Algorithm | Role | Data Requirement | MVP Status |
|---|---|---|---|
| **TF-IDF + Cosine Similarity** | Duplicate candidate ranking | Text descriptions + manually labeled pairs for eval | **Core (MVP)** |
| **Random Forest** *(or rule baseline)* | Priority suggestion (`LOW`/`MEDIUM`/`HIGH`) | Reliable staff-reviewed priority labels (else rules) | **Core (MVP)** |
| **DBSCAN** | Spatial hotspot clustering | Sufficient valid lat/lng coordinates | Optional / Candidate (`DEC-12`) |
| **ARIMA** | Volume forecasting | Long, regular monthly/weekly history | Post-MVP only |

---

## 14. Dataset Requirements and Limitations

### 14.1 Permitted Data Sources
- **Primary:** Reports from consenting pilot users or a supervised academic pilot (minimal personal data).
- **Approved Municipal Data:** Anonymized municipal/ward records obtained with explicit permission.
- **Secondary Public Data:** Appropriately licensed, official aggregate datasets after checking provenance and terms.
- **Synthetic Data:** Generated sample records for development, UI testing, and demos — **must be clearly labeled synthetic** and never presented as real municipal statistics.
- **Prohibited:** Scraping private social-media groups/accounts, obtaining personal data without consent, or accessing another platform's non-public complaint database.

### 14.2 Minimum Data Dictionary (SRS v1.1 Sec 12.2)

| Data Group | Example Fields | Analytical Use |
|---|---|---|
| Report text | `title` *(if kept)*, `description`, `category` | Search, category summary, TF-IDF duplicate candidates |
| Time | `created_at`, `changed_at`, `resolved_at` | Trends, aging, resolution-time distribution (median + spread) |
| Location | `ward_id`, `latitude`, `longitude` | Ward summaries, optional DBSCAN hotspots |
| Workflow | `status`, `department_id`, `assigned_at` | Pending workload, service performance |
| Priority labels | `staff_reviewed_priority` / `official_priority` | Train/evaluate Random Forest (if sufficient) |
| Duplicate labels | Report pair IDs, reviewer decision | Evaluate similarity threshold & false positives |

### 14.3 Data Cleaning & Documentation Requirements
- Remove exact duplicates and detect repeated imports.
- Standardize category names, ward labels, UTC dates, and status strings.
- Validate coordinate ranges and flag/exclude invalid coordinates (do not invent coordinates).
- Handle missing values explicitly (no silent fabrication).
- Split train/validation/test sets **before** fitting preprocessors to avoid leakage.
- **Dataset Honesty Rule:** Document source, collection method, real/synthetic status, time period, record count, fields, missingness, cleaning steps, label definitions, bias, and limitations. Never invent metrics.

---

## 15. OOP Classes and Responsibilities

Both documents encourage clean, practical OOP without forcing artificial inheritance.

### 15.1 Model / Entity Classes (`models/`)
- `agent.md` maps directly to DB tables: `Role`, `User`, `Ward`, `Department`, `IssueCategory`, `Issue`, `IssueMedia`, `Assignment`, `IssueStatusHistory`, `IssueComment`, `Notification`, `DuplicateCandidate`, `ModelPredictionLog`, `AuditLog`.
- SRS v1.1 Appendix A.3 suggests `User`, `Citizen(User)`, `MunicipalOfficer(User)`, `Administrator(User)`, `CivicReport`.
- *Note:* SQLAlchemy RBAC models generally work more cleanly with a single `User` entity linked to a role (`Role` FK or enum) rather than forcing table inheritance; SRS A.3 itself cautions *"do not force inheritance just to demonstrate the four OOP pillars."* Confirm in `DEC-14`.

### 15.2 Service Classes (`services/`)
| Class | Responsibility |
|---|---|
| `AuthService` | Registration, authentication, password hashing/verification, token/session handling, active-user check. |
| `IssueService` / `ReportService` | Create/validate reports, generate tracking code, scoped listing/detail retrieval, upload coordination. |
| `StatusWorkflowService` | Enforce transition map, update report status, append status-history row inside transaction. |
| `AssignmentService` | Assign/reassign department/officer, close prior active assignment, preserve history inside transaction. |
| `NotificationService` *(optional)* | Create in-app notifications, optional safe email dispatch/retry. |
| `AuditService` | Write immutable audit log entries for privileged actions without logging secrets. |
| `AnalyticsService` | Build scoped database-backed dashboard summaries, trends, resolution times, workload metrics. |

### 15.3 Independent Algorithm Classes (`algorithms/` or `ml/`)
| Class | Key Methods | Independence Rule |
|---|---|---|
| `DuplicateDetector` (`DuplicateDetectionService`) | `find_similar(new_text, candidates)`, `score_pair(text_a, text_b)` | No FastAPI request or DB session inside class |
| `PriorityPredictor` (`PriorityPredictionService`) | `load_model(path)`, `predict_priority(features)` (+ rule-based fallback class if needed) | Graceful fallback if model unavailable |
| `HotspotAnalyzer` (`HotspotAnalysisService`, optional) | `cluster_locations(points, eps, min_samples)`, `summarize_clusters(...)` | Returns approximate centers & aggregates only |
| `ForecastService` (optional post-MVP) | Time-series aggregation, naive baseline comparison, ARIMA forecast | Only if sufficient historical data exists |

---

## 16. Security and Privacy Requirements

### 16.1 Security Controls
- **Passwords:** Hash using modern algorithm (`Argon2` or `bcrypt` — confirm in `DEC-18`). Never store or log plaintext passwords.
- **Authentication Mechanism:** Choose **one** approach consistently — JWT in `Authorization: Bearer` header **or** secure `HttpOnly` cookie sessions with CSRF protection (`DEC-17`).
- **Secrets Management:** Load secrets, DB credentials, and API keys from environment variables. Commit `.env.example`, **never** real `.env`.
- **Input & Query Safety:** Server-side Pydantic validation; parameterized SQLAlchemy queries only (no string concatenation in SQL); escape user-generated content in UI to protect against XSS.
- **File Upload Security:** Restrict by allowed extension, MIME type, **actual file content** (magic bytes/image decoding), and max file size. Rename stored files safely (do not trust user filenames). Store **outside** executable web directories and serve private evidence only through authorized access. Strip EXIF metadata if practical.
- **Rate Limiting:** Apply rate limits on login, report submission, and public tracking lookup endpoints (`DEC-19`). (CAPTCHA only if justified.)
- **Safe Error Messages:** Never expose stack traces, SQL errors, or whether an email exists during login/password reset.
- **Transport & Logging:** HTTPS in deployment; never log passwords, tokens, or unnecessary personal data.
- **Backup & Restore:** Document and test database backup and restoration in a test environment.

### 16.2 Privacy & Responsible Use Controls
- **Data Minimization:** Collect only necessary personal information; explain clearly what is collected, why, and who can see it.
- **Identity Protection:** Hide reporter names, emails, phone numbers, and exact addresses on public pages, public tracking responses, and maps.
- **Approximate Locations:** Allow landmarks/approximate pins rather than requiring exact home addresses. Aggregate/blur public map points.
- **Image Guidance:** Discourage uploading faces, citizenship/identity documents, private conversations, or unrelated personal material.
- **Separate Notes:** Internal staff notes never returned to citizens.
- **Synthetic/Anonymized Data:** Use anonymized or clearly labeled synthetic data in screenshots, demos, ML, and Git repositories.
- **Retention & Deletion:** Define retention periods, soft deactivation, and a documented correction/deletion/anonymization procedure (`DEC-20`).
- **Emergency Notice:** Prominently inform users that this system is **not** an emergency response service and direct them to official emergency channels for urgent threats (`DEC-23`).
- **Human-in-the-Loop ML:** Never automatically deny, reject, merge, or deprioritize a complaint solely based on an ML output.

---

## 17. Recommended Development Sequence

Following the **Golden Rule** from `agent.md` Section 14 (Requirements → Design → Database → Backend → API Tests → Frontend → Integration → Analytics/Algorithms → Final Testing):

| Phase | Name | Key Activities | Exit Condition |
|---|---|---|---|
| **1** | **Requirements Freeze** *(Current)* | Complete analysis; approve pilot area, roles, categories, workflow, schema/API names, auth method, stack choices, MVP & data plan. | Project owner approves checklist & decisions (`DEC-*`). |
| **2** | **System Design** | Use-case, ER, architecture, activity/workflow, sequence diagrams, frozen API contract (`docs/api/`), UI wireframes. | Design pack reviewed & approved. |
| **3** | **Database Foundation** | Finalize MySQL 8+ schema, SQLAlchemy models, Alembic migrations, seed data (clearly labeled synthetic if used); test constraints & rollbacks. | Migrations apply cleanly; core relationships tested. |
| **4** | **FastAPI Foundation** | App factory, config, DB connection, error format, health endpoint, password hashing, auth & RBAC dependencies. | App starts; auth & health checks pass. |
| **5** | **Core APIs & Tests** | Report create/list/detail, tracking code, media upload, status history, officer review/assign/status, admin CRUD, pagination. Test via `pytest` & Postman. | Core end-to-end API workflow passes. |
| **6** | **React Foundation & Integration** | Vite setup, chosen CSS framework, Router, Axios client, layouts, shared components, Citizen/Officer/Admin pages connected to real APIs. | Browser workflows use live FastAPI/MySQL data. |
| **7** | **Analytics** | Database-backed summary/trend/resolution-time charts (and optional map); reconcile dashboard figures against SQL counts. | Accurate, scoped dashboards verified. |
| **8** | **Algorithms** | Implement `TF-IDF + Cosine` first; `Random Forest` (if labels exist) or rule baseline; optional `DBSCAN`; `ARIMA` only with sufficient history. Evaluate honestly. | Measured outputs & limitations documented. |
| **9** | **Security, QA & Docs** | Permission/upload/rate-limit tests, backup/restore test, README, API docs, user guide, test report, screenshots. | Critical tests pass; defects fixed. |
| **10** | **Deployment & Demo** | Production-style config (ASGI server + HTTPS), no public dev server, repeatable setup, labeled synthetic/anonymized demo data. | Supervisor-ready project package. |

*(Note: SRS v1.1 Section 17 swaps Phases 7 and 8 — Algorithms before Analytics — whereas `agent.md` Section 14 puts Analytics before Algorithms. Both require core reporting APIs and UI working first; `agent.md`'s order is shown above because analytics dashboards verify DB queries before ML integration. Confirm if preferred.)*

### Essential QA Scenarios (12 Core Tests from `agent.md` + SRS v1.1)
1. Valid citizen report creates a unique tracking code.
2. Missing/invalid required fields return proper validation errors.
3. Invalid or oversized upload is rejected safely (`413`/`415`).
4. Citizen cannot view another citizen's private report (`403`/`404`).
5. Officer cannot access reports outside assigned scope.
6. Assignment and status history save together inside a transaction (rollback on error).
7. Invalid status transition is rejected (`409`).
8. Duplicate suggestion is never auto-merged or deleted.
9. ML model outage does not block report submission.
10. Dashboard counts match database queries and respect user scope.
11. Sensitive admin actions create audit log rows; inactive users cannot log in.
12. Database backup can be restored cleanly in a test environment.

---

## 18. Missing, Conflicting, or Unclear Requirements

Below is the complete record of items **not** silently resolved during analysis. Please review and approve/decide each item before Phase 2 (System Design).

### A. Legacy Framework Artifacts & Technical Stack Mismatches

| ID | Issue Found | `agent.md` | SRS v1.1 | Recommendation / Question |
|---|---|---|---|---|
| **DEC-01** | **APPROVED (2026-12-21) — Legacy Flask/WSGI references replaced.** | `agent.md`: `FastAPI-Migrate` (lines 27, 163), `FastAPI Blueprints` (line 236), `extensions.py` (line 244), `backend/instance/` (line 279). | SRS v1.1 p.11: production `WSGI` server. | **Approved standard FastAPI/ASGI stack:** **Alembic**, **`APIRouter`**, **Uvicorn (ASGI)**, `app/db/database.py` + `app/db/dependencies.py`, and `.env` via Pydantic Settings (no `instance/` folder, no Flask). *(Original `agent.md` and SRS PDF intentionally untouched.)* |
| **DEC-02** | **APPROVED (2026-12-21) — Technology stack frozen.** | SQLAlchemy confirmed; CSS & chart choices were open. | Still listed SQLAlchemy/raw SQL, Axios/Fetch, Plotly/Recharts, Bootstrap/Tailwind. | **Approved stack:** Python 3.11+, **FastAPI**, **Uvicorn (ASGI)**, **MySQL 8+**, **SQLAlchemy ORM**, **Alembic**, **Pydantic**; frontend (later phase): **React.js + Vite**, **JavaScript**, **Tailwind CSS**, **Axios**, **Recharts**. *(Auth method remains tracked in `DEC-17`.)* |

### B. Direct Conflicts Between `agent.md` and SRS v1.1

| ID | Conflict Area | `agent.md` | SRS v1.1 | Decision Needed |
|---|---|---|---|---|
| **DEC-03** | **APPROVED (2026-12-21) — Unified database schema finalized.** | `agent.md` listed 14 tables (`issues`, etc.). | SRS v1.1 listed 11 tables (`civic_reports`, etc.). | **Resolved in `docs/database/DATABASE_DESIGN.md`:** 15 justified tables (`roles`, `users`, `wards`, `departments`, `issue_categories`, `officer_wards`, `officer_departments`, `civic_reports`, `report_attachments`, `report_assignments`, `report_status_history`, `issue_comments`, `report_duplicates`, `model_prediction_logs`, `audit_logs`). `notifications` remains deferred pending `DEC-09`. Includes `title`, `municipality_name`, `official_priority`/`model_priority`, `resolved_at`, `ip_hash`, and `is_synthetic`. |
| **DEC-04** | **APPROVED (2026-12-21) — Non-guessable tracking code.** | "unique human-readable tracking code" | FR-05 required non-guessable code (example was sequential). | **`reference_code` must be unique, human-readable, and non-guessable** (generated via cryptographic randomness, not sequential IDs). |
| **DEC-05** | **APPROVED (2026-12-21) — Registration & guest policy.** | Registration "if enabled"; guest nullable. | Registration core MVP; `reporter_id NOT NULL`. | **Citizen self-registration enabled; guest/anonymous reporting disabled** (`civic_reports.reporter_id NOT NULL`). |
| **DEC-06** | **APPROVED (2026-12-21) — Restricted public tracking.** | Optional public lookup endpoint. | Not listed in Sec 9.2. | **Public tracking exposes only restricted, privacy-safe fields** (no reporter identity, contact info, exact private address, or internal notes; rate-limited when API is implemented). |
| **DEC-07** | **APPROVED (2026-12-21) — Exact 10 SRS statuses.** | Listed 11 statuses (included `VERIFIED`). | Listed **10 statuses** (no `VERIFIED`). | **Exact 10 SRS v1.1 statuses approved:** `SUBMITTED`, `UNDER_REVIEW`, `NEEDS_INFORMATION`, `ASSIGNED`, `IN_PROGRESS`, `ON_HOLD`, `RESOLVED`, `CLOSED`, `REJECTED`, `REOPENED`. **Do NOT add `VERIFIED`.** Initial status: `SUBMITTED`. *(Exact role-level permission details for `REOPENED`/`CLOSED`/reasons to be finalized before workflow API coding.)* |
| **DEC-08** | **APPROVED (2026-12-21) — Officer ward & department scoping.** | Scoped by assigned ward/department (missing table). | `users.department_id` only (no ward scoping). | **Officers are restricted by assigned wards AND departments** via many-to-many join tables: `officer_wards` and `officer_departments`. |
| **DEC-09** | **APPROVED (2026-12-21) — Notifications deferred.** | Optional ("if approved"). | Module 6.7 marked optional. | **Notifications deferred for MVP; no `notifications` table created in MVP.** |
| **DEC-10** | API route naming & methods | `/issues`, `/auth/me`, `/staff/issues`, `POST .../assign`, separate `.../verify`, `.../media`, `.../comments`, `/analytics/wards` | `/reports`, `/users/me`, `/officer/reports`, `PATCH .../assignment`, no separate `/verify`, `/media`, `/comments`; `/analytics/trends`, `/analytics/hotspots` | Approve **one canonical API prefix & verb set** (recommend aligning with DB table naming chosen in `DEC-03`). |
| **DEC-11** | Maps (Leaflet + OpenStreetMap) | Conditional ("if map functionality is implemented") | MVP mentions map pin; Optional mentions public hotspot map | Is Leaflet + OSM pin picker **MVP** or **optional**? Note OSM tile usage attribution rules. |
| **DEC-12** | DBSCAN & Duplicate-check timing | DBSCAN marked optional; duplicate timing flexible | DBSCAN listed as alternative 2nd algorithm (3.1) & recommended extension (11.5); duplicate check said "before *or* after submission" (6.2 vs 13.1) | **(a)** Confirm core algorithm pair: `TF-IDF + Cosine` + `Random Forest / rule baseline`, with `DBSCAN` conditional/optional? **(b)** Run duplicate check **after** submission (for officer review) or also preview **before** submission? |
| **DEC-13** | Backend folder structure (`repositories/`, `algorithms/` vs `ml/`) | No `repositories/` or `middleware/`; uses `algorithms/` | Includes `repositories/` and `middleware/`; uses `ml/` | Approve whether to use `services/` directly with SQLAlchemy or add `repositories/`, and name folder `algorithms/` or `ml/`. |
| **DEC-14** | OOP User inheritance vs single `User` class | Single `User` entity + `Role` | `Citizen(User)`, `MunicipalOfficer(User)`, `Administrator(User)` inheritance | Confirm single `User` model with role check (simpler & matches SQLAlchemy/RBAC cleanly). |
| **DEC-15** | Optional permission matrix cells | Not explicitly answered | Staff "Submit a report": Optional; Officer "Assign department/officer": If permitted; Citizen "View aggregate analytics": Optional public summary; Officer "modify users/roles": "unless explicitly authorized" | Confirm exact Yes/No for each cell in Section 4.2. |

### C. Missing / Undefined Requirements (Absent from Both Documents)

| ID | Missing Detail | Why It Matters Before System Design |
|---|---|---|
| **DEC-16** | **Validation limits & upload rules:** min/max lengths for title, description, address, notes, rejection reason; max file size (e.g., 2 MB / 5 MB); allowed image types (JPEG/PNG/WebP); max images per report; Nepal lat/lng bounding box vs global bounds. | Needed for Pydantic schemas, DB column sizes, frontend forms, and tests. |
| **DEC-17** | **APPROVED (2026-12-21) — JWT in secure HttpOnly cookies + CSRF.** | Auth choice deferred. | Auth choice deferred. | **Short-lived JWT access tokens (15 min) stored in HttpOnly, SameSite cookies (`Secure=true` in production), explicit algorithm allowlist, double-submit CSRF header protection for cookie-authenticated state-changing requests. No refresh tokens in MVP; no localStorage/sessionStorage storage.** |
| **DEC-18** | **APPROVED (2026-12-21) — Argon2id & 12-char min password.** | Hash passwords. | Argon2 or bcrypt. | **Argon2id (`argon2-cffi`), minimum password length 12 characters. No plaintext storage or logging. No password reset or email verification yet.** |
| **DEC-19** | **APPROVED (2026-12-21) — Rate limiting & restricted CORS.** | Rate limits required. | Rate limits & CORS required. | **Configurable rate limiting on registration, login, and auth-sensitive endpoints (in-memory for single-instance dev only). Restricted CORS using explicit env-configured origins with `allow_credentials=True` (no wildcard `*`).** |
| **DEC-20** | **Data retention, deletion & backup policy:** retention periods for reports/images/audit logs/deactivated accounts; anonymization procedure; backup frequency. | Required for Privacy & Operations docs. |
| **DEC-21** | **Partially Approved — Pilot area & 7 categories approved; municipal master data verification pending.** Approved pilot: **Chandragiri Municipality**, Kathmandu District, Bagmati Province, Nepal (supporting all official wards). **Approved categories (7):** `Road`, `Waste`, `Drainage`, `Water`, `Streetlight`, `Public Facility`, `Other`. **Still pending verification:** official ward list (numbers/names), municipal departments, official contact details, and category-to-department mappings before DB seed creation. See **Subsection D** below. | Required before database seed creation, testing, and UI dropdowns. |
| **DEC-22** | **Dataset, rule baseline & algorithm parameters:** source & size of dataset (synthetic vs pilot); exact rule-based priority rubric (`LOW`/`MEDIUM`/`HIGH`) if Random Forest labels aren't ready; TF-IDF time window, threshold strategy, and Nepali/English preprocessing approach. | Required before Phase 8 and honest academic evaluation. |
| **DEC-23** | **UI/Localization specifics:** AD (Gregorian) vs BS (Bikram Sambat) date display alongside `UTC+05:45`; exact Nepal emergency disclaimer wording/numbers; private image serving path (authenticated FastAPI endpoint). | Required for UI wireframes and security design. |
| **DEC-24** | **Optional SLA targets & sequence order:** whether category SLA targets are needed; whether Phase 7 = Analytics then Phase 8 = Algorithms (`agent.md`) or vice versa (SRS). | Minor planning alignment. |
| **DEC-25** | **SRS PDF location & filename:** `agent.md` expects the SRS PDF at `docs/requirements/`, whereas it currently sits in root as `Smart_Civic_Issue_Management_SRS.pdf.pdf`. Also confirm academic context (individual vs team project, supervisor format). | Keep repo tidy *(do not move without your approval)*. |

### D. Partially Approved Decision Detail — `DEC-21` (Pilot Municipality & Master Data)

- **Decision Status:** **Partially Approved** (pilot municipality and all 7 civic issue categories approved on 2026-12-21; official ward information, municipal departments, official contacts, and category-to-department mappings still require verification before DB seed creation).
- **Approved Pilot Location:**
  - **Municipality:** Chandragiri Municipality
  - **District:** Kathmandu
  - **Province:** Bagmati Province
  - **Country:** Nepal
- **Ward Coverage Design Requirement:** The system must be designed dynamically (database-driven `wards` table) to support **all official wards** of Chandragiri Municipality rather than hardcoding a subset.
- **Unverified Master Data (Do NOT Invent):**
  - Exact official **ward numbers and ward names/areas** — *not listed here; must be verified from official Chandragiri Municipality records before database seed creation.*
  - Official **municipal departments / sections** and **category → default department mappings** — *not listed here; must be verified before database seed creation.*
  - Official **contact details** (emails, phone numbers, office addresses) — *not listed here; must be verified before use.*
- **Approved Pilot Civic Issue Categories — APPROVED (Based on SRS v1.1 Sec 5.1 & `agent.md` Sec 2):**
  *(Approved by project owner on 2026-12-21; kept limited and non-emergency.)*
  1. **Road** — Damaged Roads & Potholes *(APPROVED)*
  2. **Waste** — Unmanaged Garbage & Waste *(APPROVED)*
  3. **Drainage** — Blocked Drainage & Sewage *(APPROVED)*
  4. **Water** — Water-Supply Problems *(APPROVED)*
  5. **Streetlight** — Broken Streetlights *(APPROVED)*
  6. **Public Facility** — Public Infrastructure & Facility Problems *(APPROVED)*
  7. **Other** — Other Local Public-Service Issues *(APPROVED)*
- **Synthetic vs. Actual Municipal Data Separation:**
  - Any synthetic/demo records created during development, testing, screenshots, or academic demonstration must be **stored separately** from actual municipal master/report data (e.g., separate seed files or test environment databases) and **clearly labeled as synthetic**.
  - Never present synthetic sample reports, invented wards, or invented departments as real Chandragiri Municipality records.
  - Because this is an academic prototype, do not imply official endorsement or integration with Chandragiri Municipality unless formal written permission is obtained.

---

*End of Project Requirement Analysis. `DEC-01` through `DEC-09` and `DEC-17` through `DEC-19` are APPROVED. `DEC-21` is partially approved (pilot municipality and 7 civic issue categories approved; official ward list, municipal departments, official contacts, and category-to-department mappings pending verification). Remaining open decisions: `DEC-10` through `DEC-16`, `DEC-20`, `DEC-22` through `DEC-25`, and pending verification items inside `DEC-21`.*
