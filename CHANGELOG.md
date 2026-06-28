# Changelog

All notable changes to the **SupportFlow AI** project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] - 2026-06-28
### Added
- **Deterministic Intelligence Suite**:
  - Jaccard token overlap-based similar ticket lookup.
  - On-blur duplicate warning card on ticket creation.
  - Keyword parsing category, subcategory, queue, and priority suger.
  - Workload metrics and overdue thresholds calculation in SLA Risk Engine.
- **Advanced Dashboard & Performance Analytics**:
  - Added KPI widgets for duplicates, SLA risk count, reopened counts, and queue age.
  - Integrated Pie and Bar charts for SLA Risk distribution, Queue Health performance indexing, and Agent active workloads.
  - Dynamic calculations in `/dashboard/summary`, `/analytics/queue-health`, and `/analytics/agent-workload`.
- **Database Schema**:
  - Migration script `002_add_ticket_tags` adding `tags` string column on the `tickets` table.
  - Auto-generated tags seeding based on category mapping.
- **Security**:
  - Swapped out `passlib` for direct standard `bcrypt` password verification to resolve library compatibility on Python 3.12.

---

## [0.2.0] - 2026-06-25
### Added
- **Backend Infrastructure**:
  - Added FastAPI server with SQLalchemy models (User, Ticket, Queue, SLA, Notification, AuditLog).
  - Configured JWT Authentication middleware with OAuth2 schema scopes.
  - Implemented initial migration script `001_initial_schema` with Alembic.
  - Created idempotent seed script injecting queues, categories, SLAs, and initial tickets.
- **Frontend Core Integration**:
  - Replaced the mock data layer with a clean client client, types mappings, and query hooks.
  - Wired routes (tickets details, queues settings, SLAs, audit feeds, analytics, and login) to the active REST API.

---

## [0.1.0] - 2026-06-15
### Added
- Initial responsive frontend layouts built using Vite, TanStack Router, Tailwind CSS, and Recharts.
- Mock API interfaces with local mock state representations.
