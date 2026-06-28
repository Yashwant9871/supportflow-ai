# Service Level Agreement (SLA) Policies

SupportFlow AI enforces target response and resolution commitments based on incident priority levels and service categories.

---

## 1. SLA Policy Targets Matrix

Default commitments seeded in the database:

| SLA Policy Name | Priority | First Response Target | Resolution Target | Applies To |
|---|---|---|---|---|
| **Critical — All Categories** | CRITICAL | 15 minutes | 2 hours | All Categories |
| **High Priority Default** | HIGH | 1 hour | 4 hours | All Categories |
| **Medium Standard** | MEDIUM | 4 hours | 24 hours | All Categories |
| **Low Best-Effort** | LOW | 8 hours | 48 hours | All Categories |
| **HR Sensitive** | MEDIUM | 2 hours | 8 hours | HR Category |

---

## 2. SLA Risk Profiles

The backend evaluates open tickets dynamically to determine their risk posture:

```mermaid
graph TD
    A[SLA Clock Starts] --> B{Time Passed?}
    B -->|Passed Due Date| C[SLA Breached]
    B -->|Under 1 Hour Left| D[SLA At Risk]
    B -->|Under 4 Hours Left OR Queue Overloaded| E[SLA Warning]
    B -->|Other| F[SLA Healthy]
```

### Risk Level Criteria
1. **Breached**:
   - *Description*: The ticket exceeded the allocated resolution target.
   - *UI Indicator*: Red badge, showing overdue time (e.g. `45m overdue`).
2. **At Risk**:
   - *Description*: High danger of breaching SLA soon.
   - *Criteria*: Remaining time < 1 hour.
   - *UI Indicator*: Amber badge.
3. **Warning**:
   - *Description*: Potential SLA bottleneck warning.
   - *Criteria*: Remaining time < 4 hours, OR critical priority ticket < 8 hours, OR the assigned queue has > 10 open tickets (queue congestion factor).
   - *UI Indicator*: Yellow badge.
4. **Healthy**:
   - *Description*: Standard operational state.
   - *Criteria*: SLA targets are fully satisfied.
   - *UI Indicator*: Green badge.

---

## 3. SLA Breach Handling & Escalation

When a ticket enters the **Warning** or **At Risk** state:
- The dashboard counts are incremented in the "Tickets at Risk" widget.
- An alert is flagged inside the queue list so managers can easily inspect hot areas.
- **Escalation**: If a ticket remains unassigned or in progress close to the breach target, managers can transition the ticket status to `ESCALATED`. This logs the `STATUS_CHANGED` action in the audit logs and triggers a notification.
- **Resolution**: When an agent resolves a ticket, the `resolved_at` timestamp is captured, stopping the SLA resolution clock.
