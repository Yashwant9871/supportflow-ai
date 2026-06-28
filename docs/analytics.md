# Dashboard & Operations Analytics

SupportFlow AI provides operations managers and administrators with real-time analytics regarding ticket volumes, queue health index, agent workloads, and SLA compliance posture.

---

## 1. Real-time Dashboard KPIs

The dashboard aggregates operational metrics:

- **Open Tickets**: Number of active tickets with status not in `RESOLVED` or `CLOSED`.
- **Pending Tickets**: Tickets with statuses indicating active blocking (e.g. `WAITING_ON_REQUESTER`, `WAITING_ON_VENDOR`).
- **Overdue Tickets**: Open tickets where the current timestamp exceeds the `due_date`.
- **SLA Compliance**: Roll-up percentage showing compliance rate across open tickets:
  $$\text{SLA Compliance} = \left( 1 - \frac{\text{Overdue Tickets}}{\text{Open Tickets}} \right) \times 100\%$$
- **Average First Response**: The average time elapsed between ticket creation and the first public comment by an agent or support manager.
- **Average Resolution Time**: The average time elapsed between ticket creation and ticket resolution (`resolved_at`).
- **Potential Duplicates**: Cumulative count of duplicate warnings triggered during creation.
- **Tickets At Risk**: Open tickets that are currently flagged with `Warning`, `At Risk`, or `Breached` SLA risk profiles.
- **SOP Suggestions Used**: Number of knowledge suggestions viewed by requesters and agents.
- **Duplicate Rate**: Percentage of overall volume flagged as potential duplicates:
  $$\text{Duplicate Rate} = \frac{\text{Duplicate Warnings}}{\text{Total Tickets}} \times 100\%$$
- **Average Queue Age**: Average age (in hours) of all open tickets.

---

## 2. Queue Health Performance Index

The backend calculates a dynamic **Health Score (0-100%)** for each queue to identify congestion hotspots:

$$\text{Health Score} = 100.0 - \text{VolumePenalty} - \text{OverduePenalty} - \text{CriticalPenalty}$$

- **Volume Penalty**: Deducts $-2.0$ points per open ticket in the queue (capped at $-30.0$ points).
- **Overdue Penalty**: Deducts $-10.0$ points per overdue ticket in the queue (capped at $-40.0$ points).
- **Critical Penalty**: Deducts $-5.0$ points per open critical ticket (capped at $-20.0$ points).

### Queue Status Bounds
- **Healthy**: Health Score $> 80\%$
- **Warning**: Health Score $50\% - 80\%$
- **Overloaded**: Health Score $< 50\%$

---

## 3. Active Agent Workload Analysis

Enables resource allocation reviews:
- **Open Work Count**: Active open tickets assigned to the agent.
- **Critical Count**: Open critical tickets assigned to the agent.
- **Overdue Work Count**: Open overdue tickets assigned to the agent.
- **Average Resolution Time**: Historical average resolution speed (in hours) for resolved tickets.
- **Distribution Chart**: Displays active assignments across agents to identify load imbalances.
