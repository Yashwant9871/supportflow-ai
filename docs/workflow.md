# Ticket Lifecycle & Service Workflows

SupportFlow AI orchestrates incoming incident tickets and service requests through standardized service operations workflows.

---

## 1. Step-by-Step Incident Workflow

```mermaid
graph TD
    A[Ticket Created] --> B{Duplicate Found?}
    B -->|Yes| C[Warn Requester & Link Existing]
    B -->|No| D[Proceed to Queue Routing]
    
    C --> D
    D --> E[Intelligent Triage & Priority Rules]
    E --> F[Auto-route to Queue]
    F --> G{Agent Assigned?}
    
    G -->|No| H[Unassigned Queue Pool]
    G -->|Yes| I[Assigned Queue & Status: ASSIGNED]
    
    H -->|Manual Claim| I
    I --> J[Status: IN_PROGRESS on response]
    J --> K[SLA Response Metric Met]
    
    J --> L{Resolution applied?}
    L -->|No| J
    L -->|Yes| M[Status: RESOLVED]
    
    M --> N{User Reopens?}
    N -->|Yes| O[Status: REOPENED]
    O --> J
    N -->|No| P[Status: CLOSED]
```

---

## 2. Phase-by-Phase Workflow Details

### 1. Ticket Creation & Auditing
- **Trigger**: Requester or Agent submits the creation form.
- **Actions**:
  - Auto-generate ticket key index `SF-XXXX`.
  - Calculate due dates based on SLA priority configurations.
  - Log audit event `TICKET_CREATED`.

### 2. Duplicate Detection Warn
- **Trigger**: User focuses out of the title input field.
- **Actions**:
  - Scans recent tickets (< 30 days old).
  - Triggers a soft warning box if similarity threshold exceed **60%**.
  - Log audit event `DUPLICATE_WARNING`.

### 3. Smart Categorization Auto-Fill
- **Trigger**: Ticket details are input.
- **Actions**:
  - Suggests Category, Subcategory, Queue, and Priority based on title token checks.
  - Logs audit actions: `CATEGORY_SUGGESTED`, `QUEUE_SUGGESTED`, `PRIORITY_SUGGESTED`.

### 4. Assignment & Response Tracking
- **Trigger**: Manager selects an agent or agent manually claims an unassigned ticket.
- **Actions**:
  - Updates status to `ASSIGNED`.
  - Sends a notification to the assigned agent.
  - Logs audit event `ASSIGNED`.
  - On the first public comment by the agent, sets status to `IN_PROGRESS` and captures the `first_response_at` timestamp.

### 5. SLA Tracking & Risk Evaluation
- **Trigger**: System tick or dashboard API request.
- **Actions**:
  - Computes remaining minutes until due date.
  - Sets SLA risk status: `Healthy`, `Warning`, `At Risk`, or `Breached`.
  - Logs audit action `SLA_RISK_UPDATED`.

### 6. Resolving & Closing Tickets
- **Trigger**: Agent clicks resolve, inputting resolution notes.
- **Actions**:
  - Sets status to `RESOLVED` and captures `resolved_at` timestamp.
  - Logs audit event `STATUS_CHANGED`.
  - Requesters can reopen the ticket (setting status to `REOPENED`, logging `REOPENED` audit), or close it (status `CLOSED`, logging `CLOSED`).
