# REST API Reference

All API communications utilize camelCase JSON payloads. Protected endpoints require authorization header credentials.

**Base URL**: `/api/v1`

---

## 1. Authentication

### `POST /auth/login`
Retrieves JWT access token.

- **Request**:
```json
{
  "email": "admin@supportflow.ai",
  "password": "Admin@123"
}
```
- **Response**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "e492b5a1-1a01-4413-8e7f-4b41b2eead92",
    "name": "Avery Chen",
    "email": "admin@supportflow.ai",
    "role": "ADMIN",
    "team": "Operations",
    "avatarColor": "oklch(0.60 0.16 30)"
  }
}
```

### `GET /auth/me`
Retrieves the logged-in user profile.
- **Headers**: `Authorization: Bearer <token>`
- **Response**: Same as `user` object above.

---

## 2. Incident & Ticket Management

### `GET /tickets`
List tickets with pagination and filtering.
- **QueryParams**:
  - `status_filter`: Filter by state (e.g. `NEW`, `IN_PROGRESS`)
  - `priority_filter`: Filter by priority (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`)
  - `queue_id`: Filter by Queue UUID
  - `search`: Case-insensitive string search on subject/description
- **Response**: Array of `TicketResponse` objects.

### `POST /tickets`
Create a new ticket.
- **Request**:
```json
{
  "title": "VPN connection failure",
  "description": "Getting split-tunnel routing errors in FortiClient.",
  "queueId": "fe0b033c-7f1b-48b0-b056-c87d8c027a72",
  "categoryId": "e492b5a1-1a01-4413-8e7f-4b41b2eead92",
  "subcategory": "VPN",
  "priority": "MEDIUM"
}
```
- **Response**: Full `TicketResponse` object with keys `id`, `key` (e.g. `SF-1085`), and SLA dates.

---

## 3. Intelligent Ticket Routing & Auditing

### `POST /tickets/check-duplicates`
Evaluates a ticket draft prior to creation.
- **Request**:
```json
{
  "title": "VPN connection drops constantly",
  "description": "Split tunnel breaks connection",
  "categoryId": "e492b5a1-1a01-4413-8e7f-4b41b2eead92"
}
```
- **Response**:
```json
{
  "duplicateScore": 0.75,
  "potentialDuplicate": true,
  "suggestedTicketId": "7a997aa5-13e6-4acf-b8c2-c18d763a18bb",
  "suggestedTicketKey": "SF-1085",
  "matchReason": "Matching keywords in title: vpn, connection",
  "suggestedCategoryId": "e492b5a1-1a01-4413-8e7f-4b41b2eead92",
  "suggestedCategoryName": "IT",
  "suggestedSubcategory": "VPN",
  "suggestedQueueId": "fe0b033c-7f1b-48b0-b056-c87d8c027a72",
  "suggestedQueueName": "IT Helpdesk",
  "suggestedPriority": "MEDIUM",
  "recommendationReason": "Ticket mentions virtual private network (VPN) connectivity issues."
}
```

### `GET /tickets/{id}/similar`
List similar tickets.
- **Response**:
```json
[
  {
    "id": "7a997aa5-13e6-4acf-b8c2-c18d763a18bb",
    "key": "SF-1085",
    "title": "VPN connection failure",
    "score": 0.75,
    "matchReason": "Matching keywords in title: vpn, connection & Same service category classification",
    "status": "NEW"
  }
]
```

### `GET /tickets/{id}/recommendations`
Get routing recommendations.
- **Response**: Same mapping as the suggestion attributes inside the check-duplicates response.

### `GET /tickets/{id}/knowledge`
List suggested SOPs.
- **Response**:
```json
[
  {
    "id": "k3",
    "title": "VPN troubleshooting decision tree",
    "category": "Network",
    "reason": "Matches keywords: vpn",
    "confidence": 0.25
  }
]
```

### `GET /tickets/{id}/sla-risk`
SLA Risk level metrics.
- **Response**:
```json
{
  "riskStatus": "Warning",
  "remainingMinutes": 1312,
  "countdownLabel": "21h 52m left"
}
```

---

## 4. Advanced Analytics & Operations Metrics

### `GET /analytics/queue-health`
- **Response**:
```json
[
  {
    "queueId": "fe0b033c-7f1b-48b0-b056-c87d8c027a72",
    "queueName": "IT Helpdesk",
    "openTicketsCount": 8,
    "resolvedTicketsCount": 12,
    "overduePercentage": 12.5,
    "averageAgeHours": 4.2,
    "averageResolutionTimeHours": 2.1,
    "criticalTicketsCount": 1,
    "healthScore": 74.0,
    "status": "Warning"
  }
]
```

### `GET /analytics/agent-workload`
- **Response**:
```json
[
  {
    "agentId": "diego-uuid",
    "agentName": "Diego Ramirez",
    "assignedCount": 12,
    "criticalCount": 1,
    "openWorkCount": 8,
    "overdueWorkCount": 2,
    "averageResolutionTimeHours": 3.4
  }
]
```
