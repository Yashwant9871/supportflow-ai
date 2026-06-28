# Database Schema & Models Reference

SupportFlow AI uses a normalized relational database schema built on **PostgreSQL**. Tables utilize UUID primary keys (`uuid-ossp` or Pydantic-generated) and timezone-aware timestamps.

---

## Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    users ||--o{ tickets : "requested_by"
    users ||--o{ tickets : "assigned_to"
    users ||--o{ ticket_comments : "authored"
    users ||--o{ notifications : "notified"
    
    queues ||--o{ tickets : "routed_to"
    queues }|--|{ users : "queue_members"
    
    categories ||--o{ tickets : "classified_under"
    categories ||--o{ subcategories : "has"
    
    slas ||--o{ tickets : "governed_by"
    
    tickets ||--o{ ticket_comments : "has"
    tickets ||--o{ ticket_attachments : "holds"
    tickets ||--o{ audit_logs : "audits"
    
    users {
        uuid id PK
        string name
        string email UK
        string hashed_password
        string role "ADMIN | SUPPORT_MANAGER | AGENT | REQUESTER"
        string team
        string avatar_color
    }

    tickets {
        uuid id PK
        string ticket_number UK
        string title
        text description
        uuid requester_id FK
        uuid assigned_agent_id FK
        uuid queue_id FK
        uuid category_id FK
        string subcategory
        string tags
        string priority "LOW | MEDIUM | HIGH | CRITICAL"
        string status "NEW | TRIAGED | ASSIGNED | IN_PROGRESS..."
        uuid sla_id FK
        timestamp due_date
        text resolution_notes
        timestamp created_at
        timestamp updated_at
        timestamp resolved_at
        timestamp closed_at
    }

    ticket_comments {
        uuid id PK
        uuid ticket_id FK
        uuid author_id FK
        text body
        boolean is_internal
        timestamp created_at
    }

    audit_logs {
        uuid id PK
        uuid actor_id FK
        string action
        string entity_type
        string entity_id
        text detail
        timestamp created_at
    }
```

---

## Data Dictionary

### Table: `users`
Represents employees, agents, and administrators.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK, Not Null | Unique identifier |
| `name` | VARCHAR(255) | Not Null | Display name of the user |
| `email` | VARCHAR(255) | Unique, Indexed, Not Null | Email address (login username) |
| `hashed_password` | VARCHAR(255) | Not Null | Bcrypt hashed password |
| `role` | VARCHAR(50) | Not Null | Role: `ADMIN`, `SUPPORT_MANAGER`, `AGENT`, `REQUESTER` |
| `team` | VARCHAR(255) | Nullable | Requester department or agent specialty |
| `avatar_color` | VARCHAR(50) | Not Null | CSS background color token for avatars |

### Table: `tickets`
Represents an incident or service request.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK, Not Null | Unique identifier |
| `ticket_number` | VARCHAR(100) | Unique, Indexed, Not Null | Humand-readable key (e.g. `SF-1024`) |
| `title` | VARCHAR(255) | Not Null | Brief summary of the ticket |
| `description` | TEXT | Not Null | Full details and repro steps |
| `requester_id` | UUID | FK -> `users.id`, RESTRICT, Not Null | Creator user reference |
| `assigned_agent_id` | UUID | FK -> `users.id`, SET NULL, Nullable | Assigned agent reference |
| `queue_id` | UUID | FK -> `queues.id`, RESTRICT, Not Null | Active Queue |
| `category_id` | UUID | FK -> `categories.id`, SET NULL, Nullable | Classified category reference |
| `subcategory` | VARCHAR(255) | Not Null, Default `""` | Subcategory classifier |
| `tags` | VARCHAR(255) | Nullable, Default `""` | Comma-separated search labels for Jaccard matching |
| `priority` | VARCHAR(50) | Not Null, Default `"MEDIUM"` | Priority: `LOW`, `MEDIUM`, `HIGH`, `CRITICAL` |
| `status` | VARCHAR(50) | Not Null, Default `"NEW"` | State: `NEW`, `TRIAGED`, `ASSIGNED`, `IN_PROGRESS`... |
| `due_date` | TIMESTAMP WITH TIMEZONE | Nullable | SLA deadline timestamp |
| `sla_id` | UUID | FK -> `slas.id`, SET NULL, Nullable | Governing SLA policy rule |
| `created_at` | TIMESTAMP WITH TIMEZONE | Not Null | Creation timestamp |
| `updated_at` | TIMESTAMP WITH TIMEZONE | Not Null | Last modification timestamp |
| `first_response_at` | TIMESTAMP WITH TIMEZONE | Nullable | First public response timestamp |
| `resolved_at` | TIMESTAMP WITH TIMEZONE | Nullable | Resolution timestamp |
| `closed_at` | TIMESTAMP WITH TIMEZONE | Nullable | Close timestamp |

### Table: `queues`
Represents support divisions (e.g. IT Helpdesk, HR support).

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK, Not Null | Unique identifier |
| `name` | VARCHAR(100) | Unique, Not Null | Queue name |
| `description` | TEXT | Nullable | Queue scope details |

### Table: `slas`
Governing SLAs details.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK, Not Null | Unique identifier |
| `name` | VARCHAR(100) | Unique, Not Null | SLA policy name |
| `priority` | VARCHAR(50) | Not Null | Matching priority level |
| `first_response_minutes` | INT | Not Null | Minutes to respond |
| `resolution_minutes` | INT | Not Null | Minutes to resolve |
| `applies_to` | VARCHAR(100) | Not Null | Target category name or `"ALL"` |

### Table: `ticket_comments`
Comments and internal notes on ticket threads.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK, Not Null | Unique identifier |
| `ticket_id` | UUID | FK -> `tickets.id`, CASCADE, Not Null | Ticket association |
| `author_id` | UUID | FK -> `users.id`, RESTRICT, Not Null | Author user reference |
| `body` | TEXT | Not Null | Comment body |
| `is_internal` | BOOLEAN | Not Null, Default `True` | Internal note visibility flag |
| `created_at` | TIMESTAMP WITH TIMEZONE | Not Null | Comment timestamp |

### Table: `audit_logs`
Immutable tracking records.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | UUID | PK, Not Null | Unique identifier |
| `actor_id` | UUID | FK -> `users.id`, SET NULL, Nullable | Actor user reference |
| `action` | VARCHAR(100) | Not Null | Action tag (e.g. `STATUS_CHANGED`, `DUPLICATE_WARNING`) |
| `entity_type` | VARCHAR(100) | Nullable | Target database table name |
| `entity_id` | VARCHAR(100) | Nullable | PK of target database record |
| `detail` | TEXT | Nullable | Explanation detail log |
| `created_at` | TIMESTAMP WITH TIMEZONE | Not Null | Action timestamp |
