import re
import uuid
from datetime import datetime, timezone
from typing import List, Dict, Any, Tuple, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.ticket import Ticket
from app.models.category import Category
from app.models.queue import Queue
from app.models.user import User
from app.models.sla import SLA
from app.schemas.ticket import SimilarTicketResponse, RecommendationResponse, KbSuggestionResponse, SlaRiskResponse

# Static list of KB articles matching the frontend
KB_ARTICLES = [
    {"id": "k1", "title": "How to reset MFA on a corporate device", "category": "Access & Identity", "keywords": ["mfa", "reset", "2fa", "device", "identity", "phone"]},
    {"id": "k2", "title": "Standard laptop provisioning checklist", "category": "Hardware", "keywords": ["laptop", "macbook", "provision", "new hire", "computer", "hardware"]},
    {"id": "k3", "title": "VPN troubleshooting decision tree", "category": "Network", "keywords": ["vpn", "connect", "network", "remote", "forticlient", "cisco"]},
    {"id": "k4", "title": "Payroll discrepancy intake procedure", "category": "HR", "keywords": ["payroll", "pay", "salary", "check", "deposit", "finance", "hr"]},
    {"id": "k5", "title": "Shipment exception playbook (Logistics)", "category": "Logistics", "keywords": ["shipment", "customs", "delivery", "logistics", "freight", "carrier"]},
    {"id": "k6", "title": "Critical incident communication template", "category": "Operations", "keywords": ["incident", "outage", "sev", "communication", "critical", "template"]}
]

STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "if", "then", "else", "when", "at", "by", "from", 
    "for", "in", "out", "on", "off", "over", "under", "to", "into", "with", "about", 
    "is", "was", "were", "are", "be", "been", "being", "have", "has", "had", "do", "does", "did",
    "i", "you", "he", "she", "it", "we", "they", "me", "him", "her", "us", "them", "my", "your", 
    "his", "its", "our", "their", "this", "that", "these", "those"
}

def tokenize(text: str) -> set[str]:
    if not text:
        return set()
    text = text.lower()
    # Remove punctuation
    text = re.sub(r'[^\w\s]', ' ', text)
    # Split and remove stop words
    words = text.split()
    return {w for w in words if w not in STOP_WORDS and len(w) > 1}

def calculate_similarity_score(
    t1_title: str, t1_desc: str, t1_cat_id: Optional[uuid.UUID], t1_sub: str, t1_tags: str, t1_dept: Optional[str],
    t2_title: str, t2_desc: str, t2_cat_id: Optional[uuid.UUID], t2_sub: str, t2_tags: str, t2_dept: Optional[str],
) -> Tuple[float, List[str]]:
    reasons = []
    
    # 1. Tokenize titles
    tokens_title1 = tokenize(t1_title)
    tokens_title2 = tokenize(t2_title)
    
    # Jaccard overlap on titles
    title_intersection = tokens_title1.intersection(tokens_title2)
    title_union = tokens_title1.union(tokens_title2)
    title_score = len(title_intersection) / max(len(title_union), 1)
    
    # 2. Tokenize descriptions
    tokens_desc1 = tokenize(t1_desc)
    tokens_desc2 = tokenize(t2_desc)
    desc_intersection = tokens_desc1.intersection(tokens_desc2)
    desc_union = tokens_desc1.union(tokens_desc2)
    desc_score = len(desc_intersection) / max(len(desc_union), 1)
    
    # Weighted base similarity
    score = (title_score * 0.5) + (desc_score * 0.2)
    
    if len(title_intersection) >= 2:
        reasons.append(f"Matching keywords in title: {', '.join(list(title_intersection)[:3])}")
        
    # Category match bonus
    if t1_cat_id and t2_cat_id and t1_cat_id == t2_cat_id:
        score += 0.15
        reasons.append("Same service category classification")
        
    # Subcategory match bonus
    if t1_sub and t2_sub and t1_sub.lower().strip() == t2_sub.lower().strip():
        score += 0.15
        reasons.append(f"Identical subcategory: '{t1_sub}'")
        
    # Requester department (team) match
    if t1_dept and t2_dept and t1_dept.lower().strip() == t2_dept.lower().strip():
        score += 0.05
        reasons.append(f"Submitted by members of same department: '{t1_dept}'")
        
    # Tags match bonus
    if t1_tags and t2_tags:
        tags1 = {tag.strip().lower() for tag in t1_tags.split(",") if tag.strip()}
        tags2 = {tag.strip().lower() for tag in t2_tags.split(",") if tag.strip()}
        intersect_tags = tags1.intersection(tags2)
        if intersect_tags:
            score += min(len(intersect_tags) * 0.1, 0.2)
            reasons.append(f"Shared tags/labels: {', '.join(intersect_tags)}")
            
    # Cap score at 1.0
    score = min(score, 1.0)
    return round(score, 2), reasons

def find_similar_tickets(db: Session, ticket: Ticket, threshold: float = 0.25) -> List[SimilarTicketResponse]:
    all_tickets = db.query(Ticket).filter(
        Ticket.id != ticket.id
    ).all()
    
    t1_dept = ticket.requester.team if ticket.requester else None
    
    similar = []
    for t2 in all_tickets:
        t2_dept = t2.requester.team if t2.requester else None
        
        score, reasons = calculate_similarity_score(
            ticket.title, ticket.description, ticket.category_id, ticket.subcategory, ticket.tags, t1_dept,
            t2.title, t2.description, t2.category_id, t2.subcategory, t2.tags, t2_dept
        )
        
        if score >= threshold:
            similar.append(
                SimilarTicketResponse(
                    id=t2.id,
                    key=t2.ticket_number,
                    title=t2.title,
                    score=score,
                    match_reason=" & ".join(reasons) if reasons else "Keyword match",
                    status=t2.status
                )
            )
            
    # Sort by score descending
    similar.sort(key=lambda x: x.score, reverse=True)
    return similar[:5]

def get_category_suggestions(db: Session, title: str, description: str) -> RecommendationResponse:
    text = (title + " " + description).lower()
    
    # 1. Rule matching criteria
    rules = [
        {
            "category": "IT", "subcategory": "VPN", "queue": "IT Helpdesk", "priority": "MEDIUM",
            "keywords": ["vpn", "forticlient", "cisco", "anyconnect", "split tunnel", "disconnected", "remote access"],
            "reason": "Ticket mentions virtual private network (VPN) connectivity issues."
        },
        {
            "category": "IT", "subcategory": "Hardware", "queue": "IT Helpdesk", "priority": "HIGH",
            "keywords": ["macbook", "laptop", "screen", "keyboard", "flicker", "boot", "hardware", "crashed", "monitor", "display"],
            "reason": "Ticket indicates local hardware/physical device errors."
        },
        {
            "category": "IT", "subcategory": "Software", "queue": "IT Helpdesk", "priority": "MEDIUM",
            "keywords": ["slack", "jira", "confluence", "license", "install", "adobe", "photoshop", "editor", "docker", "vscode"],
            "reason": "Ticket references corporate application licensing or execution errors."
        },
        {
            "category": "IT", "subcategory": "Access & Identity", "queue": "IT Helpdesk", "priority": "HIGH",
            "keywords": ["reset", "password", "sso", "mfa", "2fa", "okta", "active directory", "permissions", "access denied", "locked out"],
            "reason": "Ticket contains identity authentication or credentials reset requirements."
        },
        {
            "category": "HR", "subcategory": "Payroll", "queue": "HR Support", "priority": "HIGH",
            "keywords": ["payroll", "salary", "bonus", "payslip", "deduction", "direct deposit", "tax", "overtime"],
            "reason": "Ticket targets employee payroll payments, deductions, or direct deposits."
        },
        {
            "category": "HR", "subcategory": "Leave", "queue": "HR Support", "priority": "LOW",
            "keywords": ["leave", "vacation", "pto", "holiday", "maternity", "paternity", "sick day", "absence"],
            "reason": "Ticket requests policy details or balances regarding employee leaves."
        },
        {
            "category": "HR", "subcategory": "Benefits", "queue": "HR Support", "priority": "MEDIUM",
            "keywords": ["benefits", "insurance", "health", "dental", "vision", "medical", "hsa", "401k", "pension"],
            "reason": "Ticket targets company health insurance or benefit packages."
        },
        {
            "category": "HR", "subcategory": "Onboarding", "queue": "HR Support", "priority": "HIGH",
            "keywords": ["onboard", "new hire", "start date", "welcome pack", "cohort", "remote hire"],
            "reason": "Ticket targets setup workflows for upcoming employee onboarding."
        },
        {
            "category": "Finance", "subcategory": "Expense", "queue": "Finance", "priority": "MEDIUM",
            "keywords": ["expense", "reimbursement", "expensify", "travel claim", "corporate card", "receipt"],
            "reason": "Ticket requests credit approvals or reimbursement payouts."
        },
        {
            "category": "Finance", "subcategory": "Invoice", "queue": "Finance", "priority": "MEDIUM",
            "keywords": ["invoice", "billing", "payment due", "aws bill", "vendor invoice", "po number"],
            "reason": "Ticket concerns incoming vendor invoices or corporate billing cycles."
        },
        {
            "category": "Procurement", "subcategory": "Purchase Request", "queue": "Procurement", "priority": "MEDIUM",
            "keywords": ["purchase", "buy", "procure", "order MacBook", "hardware request", "quote"],
            "reason": "Ticket requests procurement approval for purchasing resources."
        },
        {
            "category": "Procurement", "subcategory": "Contract", "queue": "Procurement", "priority": "HIGH",
            "keywords": ["contract", "sign", "nda", "agreement", "legal review", "docusign"],
            "reason": "Ticket requests signatures or legal review of NDAs or vendor contracts."
        },
        {
            "category": "Facilities", "subcategory": "Maintenance", "queue": "Facilities", "priority": "LOW",
            "keywords": ["leak", "heating", "ac unit", "light bulb", "cafeteria", "cleaning", "sink", "faucet"],
            "reason": "Ticket references physical facility repair or space configurations."
        },
        {
            "category": "Facilities", "subcategory": "Access Card", "queue": "Facilities", "priority": "HIGH",
            "keywords": ["badge", "access card", "turnstile", "key card", "lobby access", "lost card"],
            "reason": "Ticket references physical office badge access rules or credentials."
        }
    ]
    
    matched_rule = None
    for rule in rules:
        for kw in rule["keywords"]:
            if re.search(r'\b' + re.escape(kw) + r'\b', text):
                matched_rule = rule
                break
        if matched_rule:
            break
            
    # Default fallback
    if not matched_rule:
        matched_rule = {
            "category": "IT",
            "subcategory": "Software",
            "queue": "IT Helpdesk",
            "priority": "MEDIUM",
            "reason": "Default routing applied based on general keyword patterns."
        }
        
    # Resolve DB records
    cat = db.query(Category).filter(Category.name == matched_rule["category"]).first()
    q = db.query(Queue).filter(Queue.name == matched_rule["queue"]).first()
    
    # Fallbacks if database is missing tables (defensive)
    cat_id = cat.id if cat else None
    cat_name = cat.name if cat else matched_rule["category"]
    q_id = q.id if q else uuid.uuid4()
    q_name = q.name if q else matched_rule["queue"]
    
    return RecommendationResponse(
        category_id=cat_id,
        category_name=cat_name,
        subcategory=matched_rule["subcategory"],
        queue_id=q_id,
        queue_name=q_name,
        priority=matched_rule["priority"],
        reason=matched_rule["reason"]
    )

def calculate_sla_risk(db: Session, ticket: Ticket) -> SlaRiskResponse:
    if ticket.status in ["RESOLVED", "CLOSED"]:
        return SlaRiskResponse(
            risk_status="Healthy",
            remaining_minutes=0,
            countdown_label="Resolved / Closed"
        )
        
    now = datetime.now(timezone.utc)
    
    # Fallback due date if missing
    due_date = ticket.due_date
    if not due_date:
        due_date = ticket.created_at + timedelta(hours=24)
        
    # Remaining time in minutes
    diff_secs = (due_date - now).total_seconds()
    remaining_mins = int(diff_secs / 60)
    
    # Check queue load factor
    queue_open_count = db.query(func.count(Ticket.id)).filter(
        Ticket.queue_id == ticket.queue_id,
        ~Ticket.status.in_(["RESOLVED", "CLOSED"])
    ).scalar()
    
    # Risk assessment
    if remaining_mins < 0:
        status = "Breached"
        label = f"{abs(remaining_mins)}m overdue"
    elif remaining_mins < 60: # < 1 hour
        status = "At Risk"
        label = f"{remaining_mins}m left"
    elif remaining_mins < 240 or (ticket.priority == "CRITICAL" and remaining_mins < 480) or queue_open_count > 10: 
        # < 4 hours, or critical < 8 hours, or queue is heavily overloaded
        status = "Warning"
        label = f"{remaining_mins // 60}h {remaining_mins % 60}m left"
    else:
        status = "Healthy"
        label = f"{remaining_mins // 60}h left"
        
    return SlaRiskResponse(
        risk_status=status,
        remaining_minutes=remaining_mins,
        countdown_label=label
    )

def get_knowledge_suggestions(title: str, description: str) -> List[KbSuggestionResponse]:
    tokens = tokenize(title + " " + description)
    
    suggestions = []
    for art in KB_ARTICLES:
        overlap = tokens.intersection(set(art["keywords"]))
        if overlap:
            confidence = len(overlap) / len(art["keywords"])
            # Boost confidence for direct matches
            confidence = min(confidence * 1.5, 1.0)
            
            suggestions.append(
                KbSuggestionResponse(
                    id=art["id"],
                    title=art["title"],
                    category=art["category"],
                    reason=f"Matches keywords: {', '.join(overlap)}",
                    confidence=round(confidence, 2)
                )
            )
            
    # Sort by confidence descending
    suggestions.sort(key=lambda x: x.confidence, reverse=True)
    return suggestions[:3]

def get_operational_recommendations(db: Session) -> List[Dict[str, Any]]:
    recommendations = []
    
    # 1. Check queue overload
    queues = db.query(Queue).all()
    for q in queues:
        open_count = db.query(func.count(Ticket.id)).filter(
            Ticket.queue_id == q.id,
            ~Ticket.status.in_(["RESOLVED", "CLOSED"])
        ).scalar()
        
        if open_count > 10:
            recommendations.append({
                "id": f"rec-overload-{q.id}",
                "type": "warning",
                "title": f"Queue Overloaded: {q.name}",
                "message": f"The queue has {open_count} open tickets. Consider routing requests to other queues or assigning more agents.",
                "actionLabel": "View Queue"
            })
            
    # 2. Check SLA breaches
    total_open = db.query(func.count(Ticket.id)).filter(~Ticket.status.in_(["RESOLVED", "CLOSED"])).scalar()
    if total_open > 0:
        overdue_open = db.query(func.count(Ticket.id)).filter(
            ~Ticket.status.in_(["RESOLVED", "CLOSED"]),
            Ticket.due_date < datetime.now(timezone.utc)
        ).scalar()
        
        pct_overdue = (overdue_open / total_open) * 100
        if pct_overdue > 15:
            recommendations.append({
                "id": "rec-sla-risk",
                "type": "critical",
                "title": "SLA Compliance Danger",
                "message": f"{round(pct_overdue, 1)}% of open tickets are currently overdue. Assign agents to high-priority tickets immediately.",
                "actionLabel": "View Overdue"
            })
            
    # 3. Check reopen rate spike
    for q in queues:
        reopened = db.query(func.count(Ticket.id)).filter(
            Ticket.queue_id == q.id,
            Ticket.status == "REOPENED"
        ).scalar()
        total_q = db.query(func.count(Ticket.id)).filter(Ticket.queue_id == q.id).scalar()
        
        if total_q > 5 and (reopened / total_q) > 0.15:
            recommendations.append({
                "id": f"rec-reopen-{q.id}",
                "type": "info",
                "title": f"High Reopen Rate in {q.name}",
                "message": f"{round((reopened/total_q)*100, 1)}% of tickets in this queue are being reopened. Check resolution notes for quality guidelines.",
                "actionLabel": "Review Tickets"
            })
            
    # 4. Check VPN duplicates spike
    vpn_open = db.query(Ticket).filter(
        ~Ticket.status.in_(["RESOLVED", "CLOSED"]),
        (Ticket.title.ilike("%vpn%")) | (Ticket.description.ilike("%vpn%"))
    ).all()
    if len(vpn_open) >= 4:
        recommendations.append({
            "id": "rec-vpn-spike",
            "type": "warning",
            "title": "VPN Incident Cluster Detected",
            "message": f"Detected {len(vpn_open)} active VPN-related tickets. This may indicate a corporate firewall or VPN proxy outage.",
            "actionLabel": "Investigate"
        })
        
    return recommendations
