# AGENT.md — Smart Civic Issue Management System

This file is the project-wide instruction and requirements reference for AI coding agents (including Antigravity). Read it before inspecting, creating, or modifying project files. Follow it together with the approved SRS. Do not silently change project scope, stack, roles, database fields, API contracts, workflows, or security rules.

## 1. Project identity

- **Title:** Smart Civic Issue Management and Predictive Analytics System for Local Governments in Nepal.
- **Academic context:** Tribhuvan University, BCA 8th Semester, Project III.
- **Type:** Responsive web application, usable in desktop and mobile browsers.
- **Purpose:** Citizens report non-emergency civic problems; authorized municipal staff review and manage them; dashboards and algorithms provide decision support.
- **Pilot scope:** One municipality or clearly bounded pilot area with selected wards. Do not claim nationwide coverage or official municipal deployment unless confirmed.
- **SRS:** Keep the project SRS PDF in `docs/requirements/`. It is the domain and functional reference. This file records implementation decisions for this repository.

### Confirmed technology stack

| Layer | Approved technology |
|---|---|
| Frontend | React.js |
| Frontend tooling | Vite |
| Frontend language | JavaScript unless TypeScript is explicitly approved |
| Routing | React Router |
| API client | Axios (use consistently) |
| Styling | Select Bootstrap or Tailwind; do not mix without approval |
| Backend | Python 3.11+ and FastAPI |
| API | REST, JSON; multipart/form-data for uploads |
| Database | MySQL 8+ |
| ORM/migrations | SQLAlchemy and FastAPI-Migrate/Alembic |
| Data analysis | Pandas, NumPy |
| Machine learning | scikit-learn |
| Maps | Leaflet + OpenStreetMap, if map functionality is implemented |
| Testing | pytest, React Testing Library, Postman |
| Version control | Git and GitHub |

**Stack clarification:** The original SRS baseline discussed FastAPI-rendered Bootstrap/Jinja pages. The project owner later confirmed React.js as the frontend while retaining FastAPI and MySQL. Therefore, implement React as a separate frontend that calls FastAPI REST APIs. Do not use Jinja as the main application UI. Do not replace FastAPI with Node/Express or Django. Do not introduce MongoDB, PostgreSQL, microservices, Docker, Redis, or cloud ML platforms without explicit approval.

## 2. Project boundary and goals

The system handles routine, non-emergency issues such as:
- Damaged roads and potholes
- Unmanaged garbage and waste
- Blocked drainage and sewage
- Water-supply problems
- Broken streetlights
- Public infrastructure problems
- Other local public-service issues

The system is not an emergency dispatch service, a replacement for official government grievance channels, a payment/penalty system, a public social-media feed, or a native Android/iOS application in the MVP. It must not imply that submitting a report guarantees urgent intervention. For immediate danger, direct users to the appropriate official emergency service.

Goals:
1. Allow citizens to submit civic reports.
2. Generate a unique human-readable tracking code.
3. Let citizens track only their own reports and safe public updates.
4. Let authorized staff review, verify, categorize, assign, and update reports.
5. Preserve status and assignment history.
6. Let Admin manage users, roles, wards, departments, and categories.
7. Provide ward-, category-, status-, and time-based analytics.
8. Suggest possible duplicate reports using text similarity.
9. Suggest priority only when data supports it; otherwise use a transparent rule-based baseline.
10. Protect personal information and enforce authorization in the backend.

All ML/analytics outputs are decision-support only. A human officer makes final decisions about priority, duplicates, assignment, and resolution.

## 3. Users and roles

The initial MVP has exactly these three roles:

### CITIZEN
- Register/login.
- Submit an issue with title, description, category, ward/area, optional approximate location, and optional image.
- Receive a tracking code.
- View and track only their own reports.
- See permitted public status updates.
- Provide clarification where the workflow permits.

### OFFICER
- Log in using an account created/approved by Admin.
- View reports only within authorized ward/department scope.
- Review and verify reports.
- Request additional information or reject with a reason.
- Categorize and assign reports.
- Update status through valid transitions.
- Add internal notes not visible to citizens.
- Review duplicate candidates and priority suggestions.
- View operational analytics within permitted scope.

### ADMIN
- Manage users and role assignments.
- Manage wards, departments, and issue categories.
- View/manage reports across the pilot area.
- Assign/reassign reports.
- View pilot-wide analytics and audit records.
- Perform sensitive administrative actions.

The source SRS also describes `DEPARTMENT_STAFF`; defer this role unless the project owner explicitly approves it. Keep the MVP to CITIZEN, OFFICER, ADMIN. Do not add roles automatically.

### Authorization rules
- Every protected API must check authentication and authorization on the FastAPI backend.
- Hiding a frontend button is not security.
- Citizens can access only their own private reports.
- Officers can access only reports in their assigned scope.
- Internal notes must never appear in citizen responses.
- Staff accounts must not have unrestricted public self-registration.
- Never trust user ID, role, ward, or ownership claims supplied by the browser without server-side verification.
- Hash passwords; never store plaintext passwords.
- Prefer active/inactive account states over deleting accounts referenced by history.

## 4. Functional requirements

### Authentication
Citizen registration (if enabled), login, logout/token or session invalidation, current-user profile, password hashing, role authorization, safe errors, account activation/deactivation, admin-controlled staff accounts.

### Citizen reporting
A report should include:
- Unique tracking code
- Title and description
- Category
- Ward
- Address, landmark, or approximate location text
- Optional latitude/longitude
- Optional image metadata
- Reporter reference (nullable only if an approved guest flow is used)
- Status, priority label if applicable, and timestamps

Validate required fields, lengths, coordinates, and uploads. Do not require an exact home pin; a landmark or approximate location may be sufficient.

### Tracking
Citizens list and open their own reports. An optional public tracking-code endpoint must be rate-limited and return only safe fields. Never expose reporter email/phone, exact private address, internal notes, or staff-only data.

### Officer workflow
Review and filter scoped reports; verify/request information/reject with reason; assign/reassign; update valid statuses; add public updates or internal notes; review duplicate suggestions and priority suggestions. No automatic merging or automatic rejection.

### Admin
Manage users, roles, wards, departments, categories, reports, audit records, and analytics.

### Analytics
Database-backed counts and summaries by status, ward, category, and time; resolution time where meaningful. Dashboard figures must come from database queries, not hardcoded examples. Label synthetic/demo data clearly.

### Notifications
In-app/email notifications may be added if approved. Core workflows must still work if email is unavailable. Avoid exposing private information in notification previews.

## 5. Issue lifecycle and business rules

The SRS proposes these statuses:
`SUBMITTED`, `UNDER_REVIEW`, `NEEDS_INFORMATION`, `VERIFIED`, `ASSIGNED`, `IN_PROGRESS`, `ON_HOLD`, `RESOLVED`, `REOPENED`, `CLOSED`, `REJECTED`.

Before implementation, document and approve the exact allowed transitions and which role may perform each one. Implement a transition map in a service. Reject invalid transitions. Do not permit arbitrary status values from the frontend.

Rules:
- Every status change creates a new append-only status-history row.
- Never overwrite the only record of a previous status.
- Every assignment/reassignment preserves assignment history.
- Assignment and related status-history writes must use a database transaction.
- Rejection requires a reason.
- Internal notes and public notes are separate.
- Reopening follows an approved rule.
- Duplicate suggestions never automatically delete, merge, hide, or reject reports.
- Preserve original reports and audit staff decisions.

## 6. Database requirements

### Standards
- MySQL 8+, InnoDB, `utf8mb4`.
- SQLAlchemy models and FastAPI-Migrate/Alembic migrations.
- Use primary keys, foreign keys, unique constraints, indexes, and NOT NULL constraints deliberately.
- Store timestamps in UTC; display Nepal local time in the UI.
- Validate latitude/longitude ranges.
- Use parameterized ORM/database operations; never concatenate untrusted input into SQL.
- Use transactions for multi-table operations.
- Prefer soft deactivation for users/categories/wards/departments.
- All schema changes go through migrations.
- Do not expose ORM objects directly; serialize through controlled schemas.
- No payment or money tables are required.

### Core tables
1. `roles` — role definitions.
2. `users` — citizen and staff accounts.
3. `wards` — pilot-area wards.
4. `departments` — municipal units.
5. `issue_categories` — configurable categories.
6. `issues` — main civic reports.
7. `issue_media` — uploaded evidence metadata.
8. `assignments` — assignment/reassignment history.
9. `issue_status_history` — append-only status timeline.
10. `issue_comments` — public clarifications and internal notes.
11. `notifications` — notification queue.
12. `duplicate_candidates` — potential duplicate pairs and review outcomes.
13. `model_prediction_logs` — model output/version audit.
14. `audit_logs` — sensitive/admin action history.

### Important fields
- `roles`: `id`, unique `name`, `description`.
- `users`: `id`, `role_id`, `full_name`, unique `email`, optional `phone`, `password_hash`, `is_active`, timestamps.
- `wards`: `id`, `ward_number`, `name`, optional boundary data, `is_active`.
- `departments`: `id`, `name`, optional contact email, `is_active`.
- `issue_categories`: `id`, unique `name`, `description`, optional `default_department_id`, `is_active`.
- `issues`: `id`, unique `tracking_code`, nullable `reporter_id`, `category_id`, nullable `ward_id`, `title`, `description`, optional `address_text`, nullable `latitude`/`longitude`, `status`, nullable `priority_label`, timestamps.
- `issue_media`: issue ID, stored filename, safe original filename, MIME type, file size, uploader, timestamp.
- `assignments`: issue, department, optional assigned user, assigning user, assigned/ended timestamps, note.
- `issue_status_history`: issue, old/new status, actor, public/internal note, timestamp.
- `issue_comments`: issue, author, body, `PUBLIC`/`INTERNAL`, timestamp.
- `notifications`: user, optional issue, safe title/body, read/created timestamps.
- `duplicate_candidates`: issue, candidate issue, similarity score, review status, reviewer, timestamp.
- `model_prediction_logs`: issue, model name/version, predicted label, optional calibrated confidence, safe feature summary, timestamp.
- `audit_logs`: nullable actor, action, entity type/ID, safe metadata, optional IP hash, timestamp.

Relationships: one role to many users; one ward/category to many issues; one issue to many media/status-history/assignment/comment records; users author comments and audit events.

Suggested enums:
- Roles: `CITIZEN`, `OFFICER`, `ADMIN`.
- Status: values listed in Section 5.
- Priority: `LOW`, `MEDIUM`, `HIGH`. Do not add `CRITICAL` without an approved policy.
- Duplicate review: `PENDING`, `CONFIRMED_DUPLICATE`, `NOT_DUPLICATE`.
- Comment visibility: `PUBLIC`, `INTERNAL`.

Suggested indexes: unique users.email, roles.name, issue_categories.name, issues.tracking_code; indexes on issues `(status, created_at)`, `(ward_id, category_id)`, `(category_id, created_at)`; assignments by assignee/end state; status history by `(issue_id, changed_at)`. Validate coordinate ranges and upload size. Prevent duplicate self-pairs and repeated unordered pairs. Preserve historical references with safe FK delete rules. The SRS SQL fragment is only a sketch, not a complete migration.

## 7. Architecture and folder responsibilities

### React frontend
- Citizen, officer, and admin pages.
- React Router navigation.
- Shared API client using Axios.
- Forms, validation feedback, loading/empty/success/error states.
- Responsive and accessible layouts.
- Show role-appropriate controls, but rely on backend authorization for security.
- Never store DB credentials or privileged secrets in frontend code.

Suggested page groups:
- Auth: login, citizen registration.
- Citizen: dashboard, submit report, my reports, report details/tracking.
- Officer: queue, review, assignment/status management, duplicate review, analytics.
- Admin: dashboard, users, wards, departments, categories, reports, audit.
- Shared: navigation, forms, tables, status labels, alerts, loaders.

### FastAPI backend
Use an application factory and FastAPI Blueprints. Keep routes thin.
- `routes/`: HTTP parsing, auth/authorization, response formatting.
- `services/`: workflow/business rules, assignment, status, notification, audit.
- `models/`: SQLAlchemy entities and relationships.
- `schemas/`: validation and serialization.
- `algorithms/`: independent algorithm classes.
- `utils/`: security, upload handling, tracking-code generation.
- `config.py`: environment configuration.
- `extensions.py`: FastAPI extension setup.
- `migrations/`: schema migrations.
- `tests/`: unit, API, integration, permission tests.

Suggested repository layout:

```text
Smart-Civic-Issue-System/
├── AGENT.md
├── README.md
├── .gitignore
├── docs/
│   ├── requirements/
│   ├── diagrams/
│   ├── api/
│   └── decisions/
├── database/
│   ├── schema/
│   └── seed/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── extensions.py
│   │   ├── models/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── schemas/
│   │   ├── algorithms/
│   │   └── utils/
│   ├── migrations/
│   ├── tests/
│   ├── scripts/
│   ├── ml_data/
│   ├── model_artifacts/
│   ├── instance/
│   ├── .env.example
│   └── requirements.txt
└── frontend/
    ├── public/
    ├── src/
    │   ├── api/
    │   ├── assets/
    │   ├── components/
    │   ├── features/
    │   ├── layouts/
    │   ├── pages/
    │   ├── routes/
    │   ├── hooks/
    │   ├── context/
    │   └── utils/
    ├── .env.example
    └── package.json
```

Do not generate all folders/files at once. Create only what the current approved phase requires.

## 8. API contract

Base prefix: `/api/v1`. Use JSON except multipart uploads. Use GET/POST/PATCH; DELETE only when genuinely safe and approved. Use consistent error objects with stable machine-readable codes. Validate body, query, path IDs, statuses, and files. Paginate lists. Enforce backend auth, role, ownership, ward, and assignment scope. Never return stack traces or secrets.

Proposed groups (final contract must be documented in `docs/api/`):

**Auth**
- `POST /api/v1/auth/register` — citizen registration if enabled.
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/logout`
- `GET /api/v1/auth/me`

**Citizen**
- `POST /api/v1/issues`
- `GET /api/v1/issues/mine`
- `GET /api/v1/issues/<id>` — scoped details.
- `GET /api/v1/track/<tracking_code>` — optional public-safe, rate-limited tracking.
- `POST /api/v1/issues/<id>/media`
- `POST /api/v1/issues/<id>/comments`

**Officer**
- `GET /api/v1/staff/issues`
- `PATCH /api/v1/staff/issues/<id>/verify`
- `POST /api/v1/staff/issues/<id>/assign`
- `PATCH /api/v1/staff/issues/<id>/status`
- Duplicate review and priority-suggestion endpoints only if implemented.

**Admin**
- User, ward, department, and category management endpoints with Admin-only authorization.

**Analytics**
- `GET /api/v1/analytics/summary`
- `GET /api/v1/analytics/wards`
- Add category/status/time-series endpoints only as needed.

React must consume the documented contract, not guess endpoint names or payload fields.

## 9. Algorithms

At least two meaningful algorithms/decision methods are expected academically. The recommended core pair is TF-IDF + cosine similarity and Random Forest when labels exist. Choose based on actual data and evaluate honestly.

### 9.1 TF-IDF + cosine similarity — duplicate candidates
Purpose: rank reports whose descriptions may refer to the same issue.
1. Normalize text (trim whitespace, lowercase where appropriate, remove obvious noise).
2. Handle Nepali, English, mixed-language text, spelling variation, and transliteration carefully.
3. Convert descriptions to TF-IDF vectors.
4. Compare a new report with candidate reports using cosine similarity.
5. Optionally narrow by same/nearby ward and recent time window.
6. Return ranked candidates and scores to authorized staff.
7. Officer confirms/dismisses; preserve original reports and audit the decision.

A score is not proof of duplication. Select a threshold using validation data. Evaluate precision/recall or precision@k on manually reviewed pairs and inspect false positives/negatives. Do not claim robust Nepali semantic understanding without testing.

Suggested class:
`DuplicateDetector.find_similar(new_description, candidate_reports)`
`DuplicateDetector.score_pair(text_a, text_b)`

### 9.2 Random Forest — priority suggestion
Purpose: suggest `LOW`, `MEDIUM`, or `HIGH`; officer decides final priority.
Possible features: category, reported severity/impact rubric, reliably collected affected-person estimate, issue duration/date, lawful ward/service context, explicitly reported safety/access impact.

Steps: obtain officer-reviewed labels; clean missing/duplicate/inconsistent data; split into train/test sets (stratified where suitable); encode categorical features; train `RandomForestClassifier`; evaluate per-class precision/recall/F1, confusion matrix and macro-F1; compare with a simple baseline; version the model and preprocessing pipeline; store prediction/model version; show it as a suggestion.

If reliable labeled data is unavailable, use a transparent rule-based baseline and state the limitation. Never fabricate labels or accuracy. Never automatically reject, hide, or deprioritize a complaint.

Suggested class:
`PriorityPredictor.load_model(model_path)`
`PriorityPredictor.predict_priority(issue_features)`

### 9.3 DBSCAN — optional geographic hotspot analysis
Use only if enough valid, privacy-safe coordinates exist. Use an appropriate geographic distance metric (haversine for lat/long when configured correctly); experiment with `eps` and `min_samples`; label clusters/noise; show aggregate counts and filters. Clusters need human interpretation. Dense reporting may reflect reporting access rather than actual issue prevalence. Do not publish exact household locations.

Suggested class: `HotspotAnalyzer.cluster_locations(...)`, `summarize_clusters(...)`.

### 9.4 ARIMA — optional forecasting
Only use with a sufficiently long, consistently collected monthly time series. Aggregate monthly counts, inspect missing periods/trend/seasonality, compare with a naive baseline, use time-ordered validation (never random shuffle), and report MAE/RMSE. Forecasts are estimates. Do not force ARIMA into a small-data prototype.

Algorithm classes must be independent of FastAPI request objects and database sessions. Pass validated data in and return structured results. Optional model failure must not block report submission.

## 10. Dataset and evaluation

Permitted sources:
- Approved, anonymized municipal/ward data with permission.
- Synthetic data clearly labeled synthetic.
- Volunteer reports collected with informed consent and minimal personal information.
- Public datasets after checking license, terms, provenance, and suitability.

Do not scrape private groups, personal social-media accounts, or identifiable complaint records. Document source, collection method, real/synthetic status, record count, fields, cleaning, missing values, label definitions, validation method, bias, and limitations.

Evaluation:
- Random Forest: confusion matrix, per-class precision/recall/F1, macro-F1, baseline comparison.
- Duplicate detection: precision/recall or precision@k on manually labeled pairs and false-positive analysis.
- DBSCAN: reviewer inspection, parameters, excluded records.
- ARIMA: time-based holdout, MAE/RMSE, naive baseline.
Never invent metrics or claim real-world municipal impact without evidence.

## 11. OOP requirements

Use meaningful OOP, not classes created merely to claim OOP.
Possible entities: `User`, `Role`, `Ward`, `Department`, `IssueCategory`, `Issue`, `IssueMedia`, `Assignment`, `IssueStatusHistory`, `IssueComment`, `Notification`, `AuditLog`.
Possible services: `AuthService`, `IssueService`, `AssignmentService`, `StatusWorkflowService`, `NotificationService`, `AuditService`, `AnalyticsService`.
Algorithm classes: `DuplicateDetector`, `PriorityPredictor`, optional `HotspotAnalyzer`, optional `ForecastService`.

Models represent persisted entities; services implement workflows; routes handle HTTP; schemas validate/serialize; algorithms analyze independently. Use focused responsibilities, encapsulation, reusable validation, and testable methods. Avoid one giant class or route file.

## 12. Security, privacy, and non-functional requirements

Security:
- Hash passwords.
- Keep secrets in environment variables; commit `.env.example`, never real `.env`.
- Enforce backend authentication and authorization.
- Choose one authentication approach (secure cookie session or carefully configured token) and document it consistently.
- If cookie sessions are used, protect state-changing requests against CSRF.
- Validate/sanitize inputs; use parameterized database operations; escape user-generated output.
- Restrict uploads by allowed type, actual content where possible, size, and storage location. Do not trust filename/MIME header alone.
- Apply login, submission, and public-tracking rate limits.
- Use HTTPS in deployment.
- Never log passwords, tokens, or unnecessary personal data.
- Back up database and test restoration.

Privacy:
- Collect only necessary personal data and explain why/who can see it.
- Hide reporter identity/contact details on public pages/maps.
- Separate public updates from internal notes.
- Allow approximate location/landmark rather than exact home pin.
- Do not encourage uploads of faces, identity documents, private conversations, or unrelated personal material.
- Use anonymized/synthetic data in screenshots, demos, ML, and public repositories.
- Define correction, retention, and deletion/anonymization processes.
- Aggregate/blur public map data to protect households.

Non-functional:
- Usable by a first-time citizen with clear form validation.
- Accessible labels, keyboard support, visible focus, sufficient contrast.
- Responsive current desktop/mobile browsers.
- Paginated lists and indexed common queries.
- Core workflows work if ML/maps/email fail.
- Modular, maintainable routes/services/models/migrations.
- Modular monolith; no premature microservices.
- Audit status, assignment, and sensitive configuration changes.
- Unicode-ready for future English/Nepali labels.

## 13. Testing and QA

Test levels: unit tests for services/validators/status rules/algorithms; API tests for status codes/schema/validation/auth; integration tests for transactions; UI tests for forms/navigation/role views/error states; security tests for access control/uploads/rate limits; user acceptance tests for citizen/officer tasks; ML evaluation on held-out or manually labeled data.

Core scenarios:
1. Valid citizen report creates a tracking code.
2. Missing required fields produce validation errors.
3. Invalid/oversized upload is rejected.
4. Citizen cannot view another citizen's private report.
5. Officer cannot access reports outside scope.
6. Assignment and status history save together.
7. Invalid status transition is rejected.
8. Duplicate suggestion is not auto-merged.
9. Model outage does not block report submission.
10. Dashboard filters match database counts.
11. Sensitive admin actions create audit records.
12. Backup can be restored in a test environment.

A feature is not complete merely because a page renders. It must work for the intended role, validate inputs, enforce permissions, persist correct data, handle errors, and have tests.

## 14. Mandatory development sequence

Do not skip phases without explaining and receiving approval.

1. **Requirements freeze:** confirm pilot area, roles, categories, registration approach, status lifecycle, MVP, data plan, algorithm feasibility. Save approved decisions. Exit: owner approves checklist.
2. **System design:** use-case, ER, architecture, activity/workflow, sequence diagrams, UI page inventory/wireframes. Exit: diagrams reviewed.
3. **Database foundation:** finalize fields/relationships/constraints/indexes; create MySQL schema, SQLAlchemy models, migrations, seed data; test. Exit: migrations and core records work.
4. **FastAPI foundation:** app factory, config, extensions, DB, migrations, errors, validation, authentication, role/scope checks. Exit: app starts and auth works.
5. **Core APIs:** report create/list/detail, tracking code, status history, officer review/assignment/status, admin APIs, pagination. Test with Postman and automated tests. Exit: core API workflow works.
6. **React foundation/integration:** Vite, routing, layouts, shared components, API client, citizen pages, officer pages, admin pages, responsive states. Connect to tested APIs. Exit: browser workflows use real data.
7. **Analytics:** database-backed summaries/charts/maps; reconcile values with DB. Exit: accurate dashboards.
8. **Algorithms:** duplicate detection first; priority model only with labels, otherwise rule baseline; DBSCAN if coordinates allow; ARIMA only with sufficient history. Evaluate and document limitations.
9. **Security/QA/docs:** permissions, privacy, uploads, rate limits, tests, backup/restore, README, API docs, user guide, screenshots, test report.
10. **Deployment/demo:** production-style configuration, HTTPS where hosted, no public FastAPI development server, repeatable setup, anonymized/synthetic demo data, honest prototype limitations.

**Golden rule:** Requirements → design → database → backend → API tests → frontend → integration → analytics/algorithms → final testing. Do not polish the frontend before the database and core APIs are stable.

## 15. AI agent operating rules

Before editing:
1. Read this `AGENT.md` and the relevant SRS section.
2. Inspect existing project structure and relevant files.
3. Identify the current development phase and existing implementation.
4. State the exact task, planned files, and intended changes.
5. Identify conflicts or missing requirements and ask before major decisions.

While working:
- Implement only the task explicitly requested.
- Work in small, reviewable stages; never generate the entire application at once.
- Do not create future-phase code prematurely.
- Do not modify unrelated files.
- Do not silently rename tables, columns, roles, statuses, API routes, or environment variables.
- Do not replace the approved stack or add unnecessary dependencies.
- Do not claim completion without implementation and testing.
- Never invent test results, datasets, ML metrics, approvals, or deployment status.
- Explain schema/API changes and their impact before implementing.
- Use migrations for schema changes and update API docs when contracts change.
- Keep routes thin, business rules in services, validation in schemas, and algorithms isolated.
- Prefer readable code, small functions, clear names, safe errors, and consistent formatting.
- Never commit secrets or private complaint data.

Tool/command permissions:
- Read/search project files and create/edit files relevant to the approved task.
- Run local development commands and tests when possible.
- Do not delete groups of files, reset repositories, overwrite user work, change global settings, install unrelated software, publish/deploy, or run destructive DB commands without explicit approval.
- Do not run migrations against production/shared databases without explicit approval.
- Never expose credentials/tokens in output, logs, screenshots, or docs.
- Ask before adding dependencies that materially change the stack or project footprint.

After each task, report:
- What was implemented.
- Files created/modified.
- Important decisions.
- Commands to run.
- Tests actually executed and results.
- Known limitations and remaining work.
- One exact next recommended task.

If a task is broad, split it into small steps. Start with the first useful step and wait for approval before architectural, schema, or security-impacting work.

## 16. Explicitly out of scope for MVP

Do not add without approval:
- Native Android/iOS app.
- Emergency dispatch.
- Payments or fines.
- Unmoderated public social feed/comments.
- Automated government integrations.
- Automated enforcement or penalty decisions.
- Deep learning/LLM features.
- Microservices or unnecessary infrastructure.
- ARIMA without adequate historical data.
- Separate Department Staff role before three-role MVP is stable.
- Automatic duplicate merging or automatic complaint rejection.

## 17. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Too few priority labels | Rule baseline; collect reviewed labels; no fabricated metrics |
| Missing/poor coordinates | Coordinates optional; use ward/landmark; defer DBSCAN |
| Nepali spelling/transliteration | Test preprocessing; document limits |
| False duplicate suggestions | Human review; preserve reports; audit decisions |
| Privacy exposure | Minimize data; scope endpoints; aggregate maps |
| Scope creep | Protect MVP; defer optional features |
| Optional service failure | Core reporting works without ML/maps/email |
| Schema/API breakage | Migrations, tests, documented contracts |
| Synthetic data misrepresented | Label all synthetic records clearly |

## 18. MVP acceptance checklist

- [ ] Citizen registration/login works if enabled.
- [ ] Staff login works and FastAPI enforces roles.
- [ ] Citizen submits a report and receives a unique tracking code.
- [ ] Citizen sees only their own private reports.
- [ ] Officer reviews/verifies/requests information/rejects with reason.
- [ ] Officer assigns/reassigns within scope.
- [ ] Valid status transitions work; invalid transitions fail.
- [ ] Every status change and assignment is preserved in history.
- [ ] Internal notes are hidden from citizens.
- [ ] Admin manages users, wards, departments, and categories.
- [ ] Dashboard figures come from database records.
- [ ] Upload validation/privacy work if uploads are enabled.
- [ ] Duplicate suggestions are human-reviewed, never auto-merged.
- [ ] At least two meaningful algorithms/decision methods are implemented and honestly evaluated according to data availability and academic requirements.
- [ ] Core tests and authorization tests pass.
- [ ] Backup/restore procedure is documented and tested.
- [ ] README/setup/API documentation is complete.
- [ ] Synthetic data is labeled; no secrets/private data are committed.

## 19. Decision log

Add approved changes here; do not erase earlier decisions.

| Date | Decision | Reason |
|---|---|---|
| To be recorded | React frontend + FastAPI REST backend + MySQL | Confirmed project-owner stack |
| To be recorded | MVP roles: CITIZEN, OFFICER, ADMIN | Keep first release achievable; Department Staff deferred |
| To be recorded | Responsive browser application; no native mobile app in MVP | Project boundary |

## 20. First instruction to a new agent

1. Read this file.
2. Inspect the repository.
3. Locate/read the SRS in `docs/requirements/`.
4. Do not edit code immediately.
5. Summarize the current phase and what is already complete.
6. List conflicts between SRS, this file, and existing code.
7. Recommend the next small task.
8. Wait for the project owner's instruction before major implementation.

**Final principle:** Build a dependable, secure civic reporting and case-management workflow first. Add predictive analytics only when the data and evaluation plan justify them. A smaller, complete, tested, documented system is better than a large unfinished application.
