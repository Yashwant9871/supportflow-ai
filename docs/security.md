# Security & Authorization Reference

SupportFlow AI implements token-based user authentication and strict Role-Based Access Control (RBAC) to ensure internal data confidentiality and auditability.

---

## 1. Authentication (JWT Tokens)
- Users authenticate via `POST /auth/login` and receive a signed JSON Web Token (JWT).
- The token payload contains:
  - `sub`: User email address
  - `role`: Scoped security role
  - `exp`: Token expiry timestamp (defaults to 8 hours)
- Clients must attach the token to all API request headers:
  `Authorization: Bearer <JWT_TOKEN>`

---

## 2. RBAC Permissions Matrix

The platform enforces four scoped security roles:

| Feature / Action | Admin | Support Manager | Agent | Requester |
|---|:---:|:---:|:---:|:---:|
| **Create Ticket** | :white_check_mark: | :white_check_mark: | :white_check_mark: | :white_check_mark: |
| **View All Tickets** | :white_check_mark: | :white_check_mark: | :white_check_mark: | :x: (Owned only) |
| **Update Priority / Status** | :white_check_mark: | :white_check_mark: | :white_check_mark: (Assigned only) | :x: (Close/Reopen only) |
| **Assign Agent to Queue** | :white_check_mark: | :white_check_mark: | :x: | :x: |
| **Add Internal Note** | :white_check_mark: | :white_check_mark: | :white_check_mark: | :x: |
| **Configure Categories / Queues** | :white_check_mark: | :white_check_mark: | :x: | :x: |
| **Configure SLA Policies** | :white_check_mark: | :x: | :x: | :x: |
| **Inspect System Audit Logs** | :white_check_mark: | :x: | :x: | :x: |
| **View Analytics Dashboards** | :white_check_mark: | :white_check_mark: | :white_check_mark: | :x: |

---

## 3. Scoped Endpoint Security Example

Backend routes protect access using role dependencies:

```python
# backend/app/auth/dependencies.py
def require_roles(allowed_roles: List[str]):
    def dependency(current_user: User = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Operation not permitted for this user role."
            )
        return current_user
    return dependency

# Route protection example:
@router.get("/audit", response_model=List[AuditLogResponse])
def get_audit_logs(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["ADMIN"]))
):
    return db.query(AuditLog).all()
```

---

## 4. Immutable Audit Logs
Every database modification triggers an audit record:
- **Actions Logged**: `TICKET_CREATED`, `STATUS_CHANGED`, `AGENT_ASSIGNED`, `COMMENT_ADDED`, `DUPLICATE_WARNING`.
- **Properties**: Captures the `actor_id` (logged-in user), the target `entity_type` (e.g. `Ticket`), and the `detail` changes string (e.g. "Status changed from NEW to ASSIGNED").
- **Immutability**: The audit log table lacks update and delete routes.

---

## 5. File Attachment Security
To prevent malicious uploads, the upload service enforces:
- **File Type Restrictions**: Rejects executable formats. Restricts uploads to standard types (e.g. `.pdf`, `.png`, `.jpg`, `.txt`, `.docx`).
- **Filename Sanitization**: Replaces special characters and prepends unique UUIDs to prevent file overwrites.
- **Access Scoping**: Attachments are referenced via ticket ID relations.
