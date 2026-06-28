# System Architecture

SupportFlow AI is built using a modern decoupled client-server architecture. The frontend is a type-safe single-page application (SPA) communicating with a fast, async-capable REST API backend.

---

## High-Level Architecture

The components interact as follows:

```mermaid
graph TD
    subgraph Client [Client-Side Application]
        Vite[React SPA / Vite]
        Router[TanStack Router]
        Query[TanStack Query]
    end

    subgraph API_Layer [REST API Gateway]
        FastAPI[FastAPI Server]
        Middleware[JWT & CORS Middleware]
    end

    subgraph Core_Services [Business Logic Services]
        Auth[JWT Authentication Service]
        Ticket_Mgr[Ticket CRUD Manager]
        Intel[Deterministic Intelligence Engine]
        Audit[Immutable Audit Logger]
    end

    subgraph Storage [Persistent Storage & Caching]
        Postgres[(PostgreSQL 16 DB)]
        Redis[(Redis Cache & Session Storage)]
    end

    Vite -->|HTTP Requests| Middleware
    Middleware --> FastAPI
    FastAPI --> Auth
    FastAPI --> Ticket_Mgr
    FastAPI --> Intel
    FastAPI --> Audit
    
    Auth --> Postgres
    Ticket_Mgr --> Postgres
    Intel --> Postgres
    Intel --> Redis
    Audit --> Postgres
```

---

## Ticket Operational Lifecycle

Each incident progresses through a structured finite state machine (FSM). All state transits log immutable entries to the `AuditLog` database table.

```mermaid
stateDiagram-v2
    [*] --> NEW : Ticket Created
    NEW --> TRIAGED : Category/Queue Assigned
    NEW --> ASSIGNED : Agent Allocated
    TRIAGED --> ASSIGNED : Agent Allocated
    ASSIGNED --> IN_PROGRESS : Agent Responds / Adds Note
    IN_PROGRESS --> WAITING_ON_USER : Needs Details / Assets
    WAITING_ON_USER --> IN_PROGRESS : User Comments / Replies
    IN_PROGRESS --> ESCALATED : Manager Elevated
    IN_PROGRESS --> RESOLVED : Solution Applied
    ESCALATED --> RESOLVED : Solution Applied
    RESOLVED --> CLOSED : Closed by Creator / SLA limit
    RESOLVED --> REOPENED : Reopened by User
    REOPENED --> IN_PROGRESS : Agent Re-assigns
    CLOSED --> [*]
```

---

## JWT Authentication & Session Sequence

Secure auth utilizes token headers:

```mermaid
sequenceDiagram
    autonumber
    actor User as Client Browser
    participant API as FastAPI Gateway
    participant DB as PostgreSQL User Table

    User->>API: POST /auth/login {email, password}
    API->>DB: Query User matching email
    DB-->>API: Return User record + bcrypt hash
    API->>API: Verify password using bcrypt
    API-->>User: Return JWT Token (exp: 8 hours) + User payload
    
    Note over User, API: Token stored in localStorage (supportflow.token)
    
    User->>API: GET /tickets (Headers: Authorization Bearer JWT)
    API->>API: Decrypt JWT, validate expiry, extract role
    API-->>User: Return filtered/scoped tickets list
```

---

## Component Folder Structure

```
├── .github/                  # GitHub Bug/Feature/PR templates
├── backend/                  # Python backend project root
│   ├── alembic/              # Database migration version files
│   ├── app/
│   │   ├── api/v1/           # REST endpoints routers (auth, tickets, audit...)
│   │   ├── auth/             # JWT encryption and role dependency hooks
│   │   ├── models/           # SQLAlchemy Declarative base schemas
│   │   ├── schemas/          # Pydantic validation & serialization schemas
│   │   ├── services/         # Audit writing and rule intelligence logic
│   │   ├── config.py         # Config loader
│   │   ├── database.py       # Engine session maker
│   │   ├── main.py           # FastAPI ASGI boot script
│   │   ├── seed.py           # DB seed data script
│   ├── Dockerfile
│   ├── requirements.txt
├── docs/                     # Architectural, Deployment, and API docs
├── frontend/                 # Vite/React frontend project root
│   ├── src/
│   │   ├── components/       # Layout frames and reusable UI elements
│   │   ├── lib/
│   │   │   ├── api/          # Fetch clients and endpoints service files
│   │   │   ├── auth.tsx      # React authentication contexts
│   │   │   ├── format.ts     # Formatters (SLA remaining counters)
│   │   ├── routes/           # Routing components (inbox, audit logs, analytics...)
│   ├── Dockerfile
│   ├── package.json
└── docker-compose.yml        # Production-style multi-container descriptor
```
