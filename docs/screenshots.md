# Screenshots & Capturing Guide

This guide provides instructions for capturing portfolio-grade screenshots of SupportFlow AI.

---

## Technical Specifications
- **Recommended Browser**: Google Chrome or Microsoft Edge.
- **Viewport Dimension**: 1440 x 900 px (Desktop HD).
- **Theme**: Enterprise dark mode theme (default UI colors).
- **Zoom Level**: 100%.

---

## Screenshot Catalog

### 01-login.png
- **Page Route**: `/login`
- **Purpose**: Show the secure login interface.
- **Focus Elements**: Clean card container, secure password field, and branding logo.

### 02-dashboard.png
- **Page Route**: `/`
- **Purpose**: Showcase the main operational KPIs.
- **Focus Elements**: SLA compliance percentage, active tickets count, and "Tickets at Risk" indicators.

### 03-ticket-list.png
- **Page Route**: `/tickets`
- **Purpose**: Show the ticket list inbox.
- **Focus Elements**: Search input, status/priority filters, ticket key indices, and assignee avatars.

### 04-new-ticket.png
- **Page Route**: `/tickets/new`
- **Purpose**: Show the ticket creation form.
- **Focus Elements**: Title and Description fields, and initial Category drop-down selectors.

### 05-duplicate-warning.png
- **Page Route**: `/tickets/new` (with a duplicate subject like *"VPN connection drops constantly"*)
- **Purpose**: Demonstrate the real-time duplicate alert system.
- **Focus Elements**: The warning banner detailing the matching ticket key and Jaccard similarity score.

### 06-ticket-detail.png
- **Page Route**: `/tickets/{id}`
- **Purpose**: Display the core ticket workspace.
- **Focus Elements**: Comment stream, activity feed, and internal note toggle.

### 07-intelligence-panel.png
- **Page Route**: `/tickets/{id}` (Sidebar)
- **Purpose**: Showcase ticket metadata suggestions and similar issues.
- **Focus Elements**: "Apply Suggestions" action buttons and the similar ticket recommendations lists.

### 08-sla-risk.png
- **Page Route**: `/tickets/{id}` (Sidebar)
- **Purpose**: Highlight the SLA countdown timer.
- **Focus Elements**: Live time indicator showing remaining response/resolution time.

### 09-analytics.png
- **Page Route**: `/analytics`
- **Purpose**: Visualize platform compliance.
- **Focus Elements**: Recharts components representing SLA compliance and ticket category distributions.

### 10-queue-health.png
- **Page Route**: `/analytics` (Queue Health section)
- **Purpose**: Show the health score status card.
- **Focus Elements**: Dynamically calculated health scores and overloaded status indicators.

### 11-audit-log.png
- **Page Route**: `/audit-log`
- **Purpose**: Demonstrate system compliance logging.
- **Focus Elements**: Chronological log list showing actors, actions, and target entities.

### 12-settings.png
- **Page Route**: `/settings` (or Queues / Categories pages)
- **Purpose**: Show queue and service configurations.
- **Focus Elements**: Queue management list, SLA policies table, and user role editors.
