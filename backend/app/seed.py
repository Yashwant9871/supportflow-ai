import uuid
import random
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models.base import Base
from app.models.user import User
from app.models.queue import Queue
from app.models.category import Category, Subcategory
from app.models.sla import SLA
from app.models.team import Team
from app.models.ticket import Ticket, TicketComment, TicketAttachment
from app.models.audit import AuditLog
from app.models.notification import Notification
from app.auth.password import hash_password

def seed_db():
    print("Starting database seeding...")
    db = SessionLocal()
    try:
        # 1. Seed Users
        seed_users = [
            {
                "email": "admin@supportflow.ai",
                "name": "Avery Chen",
                "password": "Admin@123",
                "role": "ADMIN",
                "team": "Platform",
                "avatar_color": "oklch(0.68 0.13 195)"
            },
            {
                "email": "manager@supportflow.ai",
                "name": "Marcus Hill",
                "password": "Manager@123",
                "role": "SUPPORT_MANAGER",
                "team": "IT Ops",
                "avatar_color": "oklch(0.62 0.15 155)"
            },
            {
                "email": "agent@supportflow.ai",
                "name": "Priya Natarajan",
                "password": "Agent@123",
                "role": "AGENT",
                "team": "IT Ops",
                "avatar_color": "oklch(0.55 0.13 220)"
            },
            {
                "email": "requester@supportflow.ai",
                "name": "Jordan Wells",
                "password": "Requester@123",
                "role": "REQUESTER",
                "team": "Sales",
                "avatar_color": "oklch(0.50 0.10 280)"
            },
            {
                "email": "diego@supportflow.ai",
                "name": "Diego Alvarez",
                "password": "Agent@123",
                "role": "AGENT",
                "team": "HR Shared Services",
                "avatar_color": "oklch(0.75 0.15 75)"
            },
            {
                "email": "sana@supportflow.ai",
                "name": "Sana Okafor",
                "password": "Agent@123",
                "role": "AGENT",
                "team": "Logistics",
                "avatar_color": "oklch(0.58 0.18 15)"
            },
            {
                "email": "liu@northstar.co",
                "name": "Liu Wei",
                "password": "Requester@123",
                "role": "REQUESTER",
                "team": "Finance",
                "avatar_color": "oklch(0.60 0.12 30)"
            },
            {
                "email": "emma@northstar.co",
                "name": "Emma Brandt",
                "password": "Requester@123",
                "role": "REQUESTER",
                "team": "Operations",
                "avatar_color": "oklch(0.55 0.14 320)"
            }
        ]

        user_objects = {}
        for u in seed_users:
            db_user = db.query(User).filter(User.email == u["email"].lower()).first()
            if not db_user:
                db_user = User(
                    email=u["email"].lower(),
                    name=u["name"],
                    hashed_password=hash_password(u["password"]),
                    role=u["role"],
                    team=u["team"],
                    avatar_color=u["avatar_color"],
                    is_active=True
                )
                db.add(db_user)
                db.flush()
                print(f"Seeded user: {u['email']}")
            else:
                # Update attributes to ensure consistency
                db_user.name = u["name"]
                db_user.role = u["role"]
                db_user.team = u["team"]
                db_user.avatar_color = u["avatar_color"]
                db.flush()
            user_objects[u["email"]] = db_user

        # 2. Seed Queues
        seed_queues = [
            {"name": "IT Helpdesk", "description": "Workstations, access, network, corporate hardware/software support"},
            {"name": "HR Support", "description": "Benefits, payroll, onboarding, leaves, policy inquiries"},
            {"name": "Finance", "description": "Expenses, corporate billing, invoicing, budget approvals"},
            {"name": "Procurement", "description": "Purchase requests, vendor onboarding, contract signatures"},
            {"name": "Facilities", "description": "Maintenance, office cards, space configuration, workspaces"},
            {"name": "Operations", "description": "Fleet support, warehouse scanners, general corporate logistics"},
            {"name": "Manufacturing", "description": "Factory instrumentation, inventory systems, manufacturing lines"},
            {"name": "Security", "description": "Access control, physical security, firewall policy exceptions"}
        ]

        queue_objects = {}
        for q in seed_queues:
            db_queue = db.query(Queue).filter(Queue.name == q["name"]).first()
            if not db_queue:
                db_queue = Queue(name=q["name"], description=q["description"])
                db.add(db_queue)
                db.flush()
                print(f"Seeded queue: {q['name']}")
            queue_objects[q["name"]] = db_queue

        # Associate users to IT Helpdesk (agent & manager)
        it_queue = queue_objects["IT Helpdesk"]
        it_queue.members = [user_objects["agent@supportflow.ai"], user_objects["manager@supportflow.ai"]]
        
        # Associate users to HR Support
        hr_queue = queue_objects["HR Support"]
        hr_queue.members = [user_objects["diego@supportflow.ai"]]

        # Associate users to Operations
        ops_queue = queue_objects["Operations"]
        ops_queue.members = [user_objects["sana@supportflow.ai"]]

        db.flush()

        # 3. Seed Categories & Subcategories
        seed_categories = {
            "IT": ["Hardware", "Software", "VPN", "Email", "Laptop"],
            "HR": ["Payroll", "Leave", "Benefits", "Onboarding"],
            "Finance": ["Expense", "Invoice", "Budget"],
            "Procurement": ["Purchase Request", "Vendor", "Contract"],
            "Facilities": ["Maintenance", "Access Card", "Workspace"]
        }

        category_objects = {}
        subcategory_map = {}
        for cat_name, subs in seed_categories.items():
            db_cat = db.query(Category).filter(Category.name == cat_name).first()
            if not db_cat:
                db_cat = Category(name=cat_name)
                db.add(db_cat)
                db.flush()
                print(f"Seeded category: {cat_name}")
            category_objects[cat_name] = db_cat
            
            subcategory_map[cat_name] = []
            for sub_name in subs:
                db_sub = db.query(Subcategory).filter(
                    Subcategory.name == sub_name,
                    Subcategory.category_id == db_cat.id
                ).first()
                if not db_sub:
                    db_sub = Subcategory(name=sub_name, category_id=db_cat.id)
                    db.add(db_sub)
                    db.flush()
                subcategory_map[cat_name].append(db_sub.name)

        # 4. Seed SLAs
        seed_slas = [
            {"name": "Critical — All Categories", "priority": "CRITICAL", "first_response_minutes": 15, "resolution_minutes": 240, "applies_to": "ALL"},
            {"name": "High Priority Default", "priority": "HIGH", "first_response_minutes": 60, "resolution_minutes": 480, "applies_to": "ALL"},
            {"name": "Medium Standard", "priority": "MEDIUM", "first_response_minutes": 240, "resolution_minutes": 1440, "applies_to": "ALL"},
            {"name": "Low Best-Effort", "priority": "LOW", "first_response_minutes": 480, "resolution_minutes": 4320, "applies_to": "ALL"},
            {"name": "HR Sensitive", "priority": "HIGH", "first_response_minutes": 30, "resolution_minutes": 240, "applies_to": "HR"}
        ]

        sla_objects = {}
        for s in seed_slas:
            db_sla = db.query(SLA).filter(SLA.name == s["name"]).first()
            if not db_sla:
                db_sla = SLA(
                    name=s["name"],
                    priority=s["priority"],
                    first_response_minutes=s["first_response_minutes"],
                    resolution_minutes=s["resolution_minutes"],
                    applies_to=s["applies_to"]
                )
                db.add(db_sla)
                db.flush()
                print(f"Seeded SLA: {s['name']}")
            sla_objects[s["name"]] = db_sla

        # 5. Seed Teams
        seed_teams = [
            {"name": "IT Operations", "description": "Core infrastructure and helpdesk engineering"},
            {"name": "HR Shared Services", "description": "Global employee support, payroll, and benefits administration"},
            {"name": "Logistics", "description": "Warehouse and distribution ops"}
        ]

        for t in seed_teams:
            db_team = db.query(Team).filter(Team.name == t["name"]).first()
            if not db_team:
                db_team = Team(name=t["name"], description=t["description"])
                db.add(db_team)
                db.flush()
                print(f"Seeded team: {t['name']}")

        # 6. Seed Tickets (60 tickets)
        ticket_titles = [
            # IT Issues
            ("Cannot access Salesforce SSO from new laptop", "IT", "Laptop"),
            ("MacBook Pro screen flickering after macOS update", "IT", "Hardware"),
            ("VPN disconnecting every 10 minutes — Frankfurt office", "IT", "VPN"),
            ("Outlook calendar invitations not syncing on iPhone", "IT", "Email"),
            ("Need elevated admin rights for SQL Server staging", "IT", "Software"),
            ("Phishing email reported by Finance team", "IT", "Email"),
            ("Slack workspace integration with Jira broken", "IT", "Software"),
            ("Mobile device management profile won't install", "IT", "Software"),
            ("Reset password request for Active Directory", "IT", "VPN"),
            ("Local admin permissions on Windows 11 workstation", "IT", "Laptop"),
            ("Monitor display blank on desk 402", "IT", "Hardware"),
            ("Request for Docker Desktop license activation", "IT", "Software"),
            # HR Issues
            ("Payroll deduction looks incorrect for November", "HR", "Payroll"),
            ("Benefits enrollment portal returns 500 error", "HR", "Benefits"),
            ("Request: bulk user provisioning for Q1 onboarding cohort", "HR", "Onboarding"),
            ("Parental leave policy document request", "HR", "Leave"),
            ("Direct deposit change verification timeline", "HR", "Payroll"),
            ("Onboarding checklist for remote designer starting Monday", "HR", "Onboarding"),
            ("Health savings account contribution updates", "HR", "Benefits"),
            ("Request to carry over unused vacation balance", "HR", "Leave"),
            ("Verifying employment credentials for mortgage", "HR", "Leave"),
            # Finance
            ("Expense report EXP-8849 failed approval chain", "Finance", "Expense"),
            ("Vendor invoice INV-2204 missing PO attachment", "Finance", "Invoice"),
            ("Q3 department budget variance explanation", "Finance", "Budget"),
            ("Incorrect exchange rate applied on travel claim", "Finance", "Expense"),
            ("Request for corporate credit card limit increase", "Finance", "Expense"),
            ("Billing inquiry from AWS for dev account billing", "Finance", "Invoice"),
            # Procurement
            ("Purchase Request PR-5502: MacBook Pro order", "Procurement", "Purchase Request"),
            ("Software renewal contract: Zoom Enterprise", "Procurement", "Contract"),
            ("New vendor screening request: Datadog", "Procurement", "Vendor"),
            ("Missing signature on lease agreement document", "Procurement", "Contract"),
            # Facilities
            ("Conference room A/V system not responding", "Facilities", "Maintenance"),
            ("WiFi extremely slow in Building C since this morning", "IT", "VPN"),
            ("Printer on 4th floor offline — error E-503", "IT", "Hardware"),
            ("Office entry badge access failed at lobby turnstile", "Facilities", "Access Card"),
            ("Desk ergonomic evaluation request", "Facilities", "Workspace"),
            ("Heating system malfunction in south wing", "Facilities", "Maintenance"),
            ("Request to book temporary desk in Berlin hub", "Facilities", "Workspace"),
            ("Leaking sink in second floor cafeteria", "Facilities", "Maintenance")
        ]

        # Let's expand this list to make sure we have exactly 60 tickets
        while len(ticket_titles) < 60:
            ticket_titles.append(
                (f"Additional service query #{len(ticket_titles)+1}", "IT", "Software")
            )

        status_list = ["NEW", "TRIAGED", "ASSIGNED", "IN_PROGRESS", "WAITING_ON_REQUESTER", "WAITING_ON_VENDOR", "ESCALATED", "RESOLVED", "CLOSED", "REOPENED"]
        priority_list = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        requester_emails = ["requester@supportflow.ai", "liu@northstar.co", "emma@northstar.co"]
        agent_emails = ["agent@supportflow.ai", "diego@supportflow.ai", "sana@supportflow.ai"]
        
        # We need to map category name to its ID
        category_ids = {name: obj.id for name, obj in category_objects.items()}
        
        # We need to map queue names to IDs
        queue_names = list(queue_objects.keys())
        
        # Keep track of ticket IDs to create comments/notifications/audit logs
        seeded_tickets = []
        
        # Set fixed random seed for reproducibility
        random.seed(42)

        for idx, (title, cat_name, sub_name) in enumerate(ticket_titles):
            t_num = f"SF-{1024 + idx}"
            
            # Check if ticket already exists
            existing = db.query(Ticket).filter(Ticket.ticket_number == t_num).first()
            if existing:
                seeded_tickets.append(existing)
                continue
                
            priority = random.choice(priority_list)
            # Weighted statuses (more active/resolved, fewer escalations)
            status = random.choices(status_list, weights=[15, 10, 15, 20, 5, 5, 5, 15, 8, 2], k=1)[0]
            
            req_email = random.choice(requester_emails)
            requester = user_objects[req_email]
            
            # Assign queue based on category
            if cat_name == "IT":
                q_name = "IT Helpdesk"
            elif cat_name == "HR":
                q_name = "HR Support"
            elif cat_name == "Finance":
                q_name = "Finance"
            elif cat_name == "Procurement":
                q_name = "Procurement"
            elif cat_name == "Facilities":
                q_name = "Facilities"
            else:
                q_name = random.choice(queue_names)
                
            queue = queue_objects[q_name]
            
            # Assign agent sometimes
            agent = None
            if status != "NEW" and random.random() > 0.15:
                agent = user_objects[random.choice(agent_emails)]
                
            # Date calculations
            created_days_ago = random.randint(0, 14)
            created_at = datetime.now(timezone.utc) - timedelta(days=created_days_ago, hours=random.randint(0, 23))
            updated_at = created_at + timedelta(hours=random.randint(0, 24))
            
            first_resp = None
            if status not in ["NEW"]:
                first_resp = created_at + timedelta(minutes=random.randint(10, 180))
                
            resolved_at = None
            if status in ["RESOLVED", "CLOSED"]:
                resolved_at = updated_at
                
            closed_at = None
            if status == "CLOSED":
                closed_at = updated_at + timedelta(hours=random.randint(1, 48))

            # SLA calculation
            sla_rule = None
            if cat_name in sla_objects:
                sla_rule = sla_objects[cat_name]
            if not sla_rule:
                # Find by priority
                for s in seed_slas:
                    if s["priority"] == priority and s["applies_to"] == "ALL":
                        sla_rule = sla_objects[s["name"]]
                        break
            
            duration_mins = sla_rule.resolution_minutes if sla_rule else 1440
            due_date = created_at + timedelta(minutes=duration_mins)

            ticket = Ticket(
                ticket_number=t_num,
                title=title,
                description=f"Reported by user. Diagnostics and logs show config/environment issue. "
                            f"Steps to reproduce: 1. Launch client 2. Trigger action. "
                            f"Business impact: {priority} level disruption.",
                requester_id=requester.id,
                assigned_agent_id=agent.id if agent else None,
                queue_id=queue.id,
                category_id=category_ids.get(cat_name),
                subcategory=sub_name,
                priority=priority,
                status=status,
                due_date=due_date,
                created_at=created_at,
                updated_at=updated_at,
                first_response_at=first_resp,
                resolved_at=resolved_at,
                closed_at=closed_at,
                sla_id=sla_rule.id if sla_rule else None,
                tags=f"{cat_name.lower()}, {sub_name.lower()}"
            )
            db.add(ticket)
            db.flush()
            
            seeded_tickets.append(ticket)
            
            # Seed audit log for ticket creation
            audit = AuditLog(
                actor_id=requester.id,
                action="TICKET_CREATED",
                entity_type="ticket",
                entity_id=str(ticket.id),
                detail=f"Ticket {ticket.ticket_number} opened: '{ticket.title}'",
                created_at=created_at,
                updated_at=created_at
            )
            db.add(audit)
            
            if agent:
                audit_assign = AuditLog(
                    actor_id=user_objects["manager@supportflow.ai"].id,
                    action="ASSIGNED",
                    entity_type="ticket",
                    entity_id=str(ticket.id),
                    detail=f"Ticket routed to queue {queue.name} and assigned to {agent.name}",
                    created_at=created_at + timedelta(minutes=5),
                    updated_at=created_at + timedelta(minutes=5)
                )
                db.add(audit_assign)
                
            if status == "ESCALATED":
                audit_esc = AuditLog(
                    actor_id=agent.id if agent else user_objects["manager@supportflow.ai"].id,
                    action="ESCALATED",
                    entity_type="ticket",
                    entity_id=str(ticket.id),
                    detail=f"Ticket escalated due to SLA threat or complexity",
                    created_at=updated_at,
                    updated_at=updated_at
                )
                db.add(audit_esc)

        print(f"Seeded {len(seeded_tickets)} tickets.")

        # 7. Seed Comments (~20 comments across resolved/assigned tickets)
        comments_pool = [
            "I checked the connection logs and it looks like a handshake error on our proxy.",
            "Can you verify if this is happening on the office network or when connected via VPN?",
            "Escalated to network engineering team. They will look into it shortly.",
            "This has been resolved. The credentials were reset and updated.",
            "Could you please confirm if this resolves the issue for you?",
            "Re-verifying with the user. The workstation logs look clear now.",
            "Workstation hardware replaced. Setting status to resolved."
        ]
        
        comments_seeded = 0
        for ticket in seeded_tickets:
            if ticket.status not in ["NEW"] and random.random() > 0.6 and comments_seeded < 25:
                agent = ticket.agent or user_objects["agent@supportflow.ai"]
                comment = TicketComment(
                    ticket_id=ticket.id,
                    author_id=agent.id,
                    body=random.choice(comments_pool),
                    is_internal=random.choice([True, False]),
                    created_at=ticket.created_at + timedelta(hours=random.randint(1, 4))
                )
                db.add(comment)
                comments_seeded += 1
                
                # Audit log for comment
                audit_comment = AuditLog(
                    actor_id=agent.id,
                    action="COMMENT_ADDED",
                    entity_type="ticket",
                    entity_id=str(ticket.id),
                    detail=f"Added {'internal' if comment.is_internal else 'public'} comment to {ticket.ticket_number}",
                    created_at=comment.created_at,
                    updated_at=comment.created_at
                )
                db.add(audit_comment)
        print(f"Seeded {comments_seeded} ticket comments.")

        # 8. Seed Notifications (10 notifications)
        notifications_seeded = 0
        for ticket in seeded_tickets:
            if ticket.assigned_agent_id and ticket.status not in ["CLOSED", "RESOLVED"] and notifications_seeded < 15:
                notification = Notification(
                    user_id=ticket.assigned_agent_id,
                    title="Ticket Assigned",
                    message=f"Ticket {ticket.ticket_number} has been assigned to you.",
                    is_read=random.choice([True, False]),
                    entity_type="ticket",
                    entity_id=str(ticket.id),
                    created_at=ticket.updated_at
                )
                db.add(notification)
                notifications_seeded += 1
        print(f"Seeded {notifications_seeded} notifications.")

        db.commit()
        print("Database seeding completed successfully.")
        
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_db()
