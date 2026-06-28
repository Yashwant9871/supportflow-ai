# SupportFlow AI

### *Enterprise Service Management & Ticket Intelligence Platform*

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688.svg?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18.3-61DAFB.svg?style=for-the-badge&logo=react&logoColor=white)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.2-3178C6.svg?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1.svg?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis-7-DC382D.svg?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![JWT](https://img.shields.io/badge/JWT-Secure-000000.svg?style=for-the-badge&logo=json-web-tokens&logoColor=white)](https://jwt.io/)
[![Alembic](https://img.shields.io/badge/Alembic-Migrations-red.svg?style=for-the-badge)](https://alembic.眠tunity.org/)

SupportFlow AI is an enterprise-grade service management and ticket intelligence platform designed for organizations with 50–500 employees. It enables IT, HR, Finance, Procurement, Operations, Facilities, and Shared Services teams to centralize requests, track SLAs, assign work, monitor queue health, and analyze operations through deterministic ticket intelligence.

---

## The Business Problem

Internal shared services teams are typically overwhelmed by:
- **Repetitive Requests**: Requesters submit the same issues, leading to redundant work.
- **Classification Errors**: Tickets are sent to the wrong queues or misclassified, resulting in routing delays.
- **SLA Breaches**: High volumes make it difficult to prioritize critical tasks.
- **Lack of Visibility**: Support leads lack real-time insights into agent workloads and queue congestion.

SupportFlow AI resolves these challenges through **deterministic ticket intelligence**—utilizing keyword-matching, token overlaps, and dynamic SLA risk evaluation without relying on expensive, unpredictable LLM services.

---

## Key Features

- **JWT Authentication & RBAC**: Scoped user access profiles (`ADMIN`, `SUPPORT_MANAGER`, `AGENT`, `REQUESTER`).
- **Real-time Duplicate Prevention**: Warns users of potential duplicates in real-time.
- **Intelligent Classification & Routing**: Suggests Category, Subcategory, Queue, and Priority based on keyword-matching rules.
- **SLA Risk countdowns**: Calculates deadlines dynamically based on queue congestion and ticket priorities.
- **SOP Suggestions**: Dynamically recommends troubleshooting procedures.
- **Queue Health Metrics**: Computes active health indexes (0-100%) for queues.
- **Agent Workload Tracking**: Visualizes task distribution across agents.
- **Immutable Audit Logging**: Records all critical ticket updates.

---

## Enterprise Workflow

```mermaid
graph TD
    A[Create Ticket] --> B[Detect Similar/Duplicate]
    B --> C[Suggest Queue/Category/Priority]
    C --> D[Assign Agent]
    D --> E[Track SLA]
    E --> F[Resolve/Close]
    F --> G[Immutable Audit Logs]
```

---

## Technology Stack

- **Backend**: Python 3.12, FastAPI, SQLAlchemy ORM, Pydantic, Bcrypt, Alembic migrations.
- **Frontend**: React 18, TypeScript, Tailwind CSS, TanStack Router, TanStack Query, Recharts.
- **Database**: PostgreSQL 16.
- **Caching**: Redis 7.
- **Infrastructure**: Docker & Docker Compose.

---

## Folder Structure

```
├── backend/                  # FastAPI backend server
│   ├── alembic/              # Database migration version files
│   ├── app/
│   │   ├── api/v1/           # API endpoints (auth, tickets, analytics...)
│   │   ├── models/           # SQLAlchemy database tables models
│   │   ├── schemas/          # Pydantic schemas (snake_case models)
│   │   ├── services/         # Rule engine & Jaccard similarity algorithms
├── docs/                     # Architectural, Deployment, and API docs
├── frontend/                 # Vite + React frontend client
│   ├── src/
│   │   ├── components/       # Layout frames & UI controls
│   │   ├── lib/api/          # REST clients and query hooks
│   │   ├── routes/           # Routing page components
└── docker-compose.yml        # Multi-container stack descriptor
```

---

## Installation & Setup

### Option 1: Docker Compose (Recommended)
1. **Clone the repository**:
   ```bash
   git clone https://github.com/username/supportflow-ai.git
   cd supportflow-ai
   ```
2. **Create a `.env` file**:
   Use the default configurations provided in `.env.example`.
3. **Start the containers**:
   ```bash
   docker compose up -d --build
   ```
4. **Access the application**:
   - Frontend: `http://localhost:3000`
   - FastAPI Interactive docs: `http://localhost:8000/docs`

### Option 2: Local Development

#### Backend Setup
1. **Navigate to backend and create virtual environment**:
   ```bash
   cd backend
   python -m venv venv
   .\venv\Scripts\activate   # Windows
   source venv/bin/activate  # macOS/Linux
   ```
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Apply migrations and seed the database**:
   ```bash
   alembic upgrade head
   python -m app.seed
   ```
4. **Start the development server**:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

#### Frontend Setup
1. **Navigate to frontend**:
   ```bash
   cd ../frontend
   npm install
   ```
2. **Start the development server**:
   ```bash
   npm run dev
   ```

---

## Demo Accounts

| Role | Email | Password | Team/Scope |
|---|---|---|---|
| **ADMIN** | `admin@supportflow.ai` | `Admin@123` | Global system configurations |
| **SUPPORT_MANAGER** | `manager@supportflow.ai` | `Manager@123` | Shared services queues management |
| **AGENT** | `priya@supportflow.ai` | `Agent@123` | IT Helpdesk |
| **REQUESTER** | `sarah@supportflow.ai` | `Requester@123` | HR & Finance operations client |

---

## API Overview

| Method | Endpoint | Description | Access |
|---|---|---|---|
| `POST` | `/auth/login` | Retrieve JWT session token | Public |
| `POST` | `/tickets/check-duplicates` | Evaluate ticket draft for duplicates | Requester / Agent |
| `GET` | `/tickets/{id}/similar` | Find similar incidents | Agent / Manager |
| `GET` | `/tickets/{id}/recommendations` | Get routing recommendations | Agent / Manager |
| `GET` | `/tickets/{id}/sla-risk` | Calculate SLA breach risk | Agent / Manager |
| `GET` | `/analytics/queue-health` | View queue health scores | Manager / Admin |
| `GET` | `/analytics/agent-workload` | View active agent workloads | Manager / Admin |

---

## Security & Auditing
- **JWT Authorization**: Enforces session parameters and role scopes.
- **RBAC**: Restricts sensitive actions to specific roles (e.g. only Admins can access audit logs).
- **Immutable Auditing**: Logs all updates to the database (without delete or update routes).

---

## Roadmap

### Completed Features (v1.0)
- [x] Multi-tenant database migrations (Alembic) and seeders.
- [x] JWT Authentication & RBAC role checks.
- [x] Real-time Jaccard ticket similarity duplicate warnings.
- [x] Rule-based category routing suggestions.
- [x] SLA risk evaluations and queue health indices.
- [x] Interactive operations dashboard and charts.

### Future Roadmap
- [ ] PGVector semantic search embeddings.
- [ ] AI Copilot comment drafter (Retrieval-Augmented Generation).
- [ ] OAuth2 / SAML Single Sign-On integration.
- [ ] Advanced ticket routing models.

---

## Documentation Index
- [Architecture & Sequence Diagrams](docs/architecture.md)
- [Database Schema & ERD](docs/database.md)
- [Incident Workflows & Lifecycles](docs/workflow.md)
- [REST API Endpoint catalog](docs/api.md)
- [SLA Risk & Penalties Formula](docs/sla.md)
- [Ticket Intelligence Algorithms](docs/ticket-intelligence.md)
- [Deployment & Security guides](docs/deployment.md)
- [Consulting Case Study](docs/case-study.md)
- [FAQ](docs/faq.md)

---

## License

Distributed under the MIT License. See [LICENSE](LICENSE) for more information.
