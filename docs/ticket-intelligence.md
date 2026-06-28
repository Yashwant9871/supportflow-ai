# Ticket Intelligence Services

SupportFlow AI implements deterministic, explainable ticket intelligence features. **No LLMs, neural network embeddings, or autonomous resolutions are used.** This ensures complete audibility, zero hallucinations, and predictable behavior.

---

## 1. Similar Ticket Engine

### The Algorithm (Token Overlap)
The similarity engine uses Python tokenization and Jaccard word set distance metrics:

1. **Tokenization**: Clean punctuation, lower-case text, and filter out common stop words:
   $$\text{Tokens} = \{ \text{words} \} \setminus \text{StopWords}$$
2. **Title Overlap**: Calculate the Jaccard similarity index on title token sets:
   $$J(\text{Title}_1, \text{Title}_2) = \frac{|\text{Title}_1 \cap \text{Title}_2|}{|\text{Title}_1 \cup \text{Title}_2|}$$
3. **Description Overlap**: Calculate the Jaccard similarity index on description token sets:
   $$J(\text{Desc}_1, \text{Desc}_2) = \frac{|\text{Desc}_1 \cap \text{Desc}_2|}{|\text{Desc}_1 \cup \text{Desc}_2|}$$
4. **Base Similarity**:
   $$\text{BaseScore} = (J_{\text{Title}} \times 0.5) + (J_{\text{Desc}} \times 0.2)$$

### Weighted Bonuses
To capture organizational context, additional weights are added:
- **Same Category**: $+0.15$
- **Same Subcategory**: $+0.15$
- **Same Department (Requester Team)**: $+0.05$
- **Tags Match**: $+0.10$ per shared tag label (capped at $+0.20$)

$$\text{FinalScore} = \min(\text{BaseScore} + \text{Bonuses}, 1.0)$$

Tickets exceeding a similarity score of **0.25 (25%)** are classified as similar.

---

## 2. Duplicate Detection
- **Trigger**: When creating a ticket, `POST /tickets/check-duplicates` scans all open tickets created in the last 30 days.
- **Action**: If a comparison exceeds a final similarity score of **0.60 (60%)**, the draft is flagged as a potential duplicate.
- **Display**: A warning banner alerts the user, showing the existing ticket key and the exact match reason (e.g. "Matching keywords in title: printer, local").

---

## 3. Intelligent Classification Suggestions
A deterministic rule engine matches draft titles and descriptions against specific keyword regular expressions to suggest Category, Subcategory, Queue, and Priority:

| RegEx / Keywords | Suggested Category | Suggested Subcategory | Suggested Queue | Priority | Reason |
|---|---|---|---|---|---|
| `vpn`, `forticlient`, `disconnect` | **IT** | VPN | IT Helpdesk | MEDIUM | Virtual Private Network issues |
| `macbook`, `screen`, `keyboard`, `monitor` | **IT** | Hardware | IT Helpdesk | HIGH | Physical device error |
| `reset`, `sso`, `okta`, `password`, `mfa` | **IT** | Access & Identity | IT Helpdesk | HIGH | Identity auth requirements |
| `payroll`, `salary`, `tax`, `payslip` | **HR** | Payroll | HR Support | HIGH | Employee payout discrepancy |
| `leave`, `vacation`, `pto`, `absence` | **HR** | Leave | HR Support | LOW | Leave balances details |
| `expense`, `billing`, `receipt`, `invoice` | **Finance** | Expense / Invoice | Finance | MEDIUM | Reimbursements or invoice due |
| `purchase`, `buy`, `order` | **Procurement** | Purchase Request | Procurement | MEDIUM | Requesting resource buying |
| `leak`, `heating`, `sink`, `faucet` | **Facilities** | Maintenance | Facilities | LOW | Space configuration/repair |
| `badge`, `turnstile`, `key card` | **Facilities** | Access Card | Facilities | HIGH | Badge access validation |

---

## 4. SLA Risk Engine
Calculates risk posture dynamically:
1. **Breached**: Remaining minutes < 0.
2. **At Risk**: Remaining minutes < 60 minutes.
3. **Warning**: Remaining minutes < 240 minutes, OR critical ticket priority < 480 minutes, OR the assigned queue has > 10 open tickets.
4. **Healthy**: Otherwise.

---

## 5. Knowledge Suggestions
Matches tokenized ticket fields against static indexes of common SOP articles:
- Computes confidence:
  $$\text{Confidence} = \frac{|\text{Tokens} \cap \text{ArticleKeywords}|}{|\text{ArticleKeywords}|} \times 1.5$$
- Suggests the top 3 matches with confidence scores.
