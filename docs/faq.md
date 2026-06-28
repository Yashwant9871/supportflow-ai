# Frequently Asked Questions (FAQ)

### 1. Why doesn't SupportFlow AI include a generative AI chatbot?
Generative AI chatbots are prone to hallucinations, require expensive LLM APIs, and can introduce security risks. SupportFlow AI focuses on **deterministic ticket intelligence**—using explainable rules, token overlap algorithms, and clear criteria to help teams manage tickets predictably and auditably.

### 2. How does the Duplicate Detection system work?
When a user drafts a ticket, the system tokenizes the title and description, filters out common stop words, and calculates a similarity score using a Jaccard word set overlap algorithm. It also adds weighted bonuses for matching categories, subcategories, or departments. If the final score exceeds **60%**, it alerts the user to the existing ticket to prevent a duplicate submission.

### 3. How are Categories and Queues suggested?
The system uses a rule-based categorization engine that matches keywords in the ticket text (e.g. `vpn`, `payroll`, `invoice`) to suggest the appropriate Category, Subcategory, Queue, and Priority, along with a clear reason for the suggestion.

### 4. How is the SLA Risk Status calculated?
The system calculates a dynamic countdown based on the ticket's priority SLA targets. It flags the ticket as:
- **Breached**: Due date has passed.
- **At Risk**: Under 1 hour remaining.
- **Warning**: Under 4 hours remaining, OR the ticket is critical priority (< 8 hours remaining), OR the assigned queue has $> 10$ open tickets (queue congestion factor).
- **Healthy**: Otherwise.

### 5. Can SupportFlow AI integrate with Jira, ServiceNow, or Slack?
Yes. The platform is built on a standard REST API, making it easy to configure webhooks or build connectors to sync tickets, trigger Slack notifications, or escalate issues to Jira and ServiceNow.

### 6. Can this support non-IT departments like HR, Finance, and Facilities?
Yes. Out of the box, the system is seeded with categories, routing rules, and queues for IT, HR, Finance, Procurement, and Facilities. The categorization engine can be customized to support additional departments.

### 7. Can we add an AI Copilot or LLM feature later?
Yes. SupportFlow AI is designed as a foundational platform. The database models, API schemas, and frontend interfaces are ready to support LLM integrations, retrieval-augmented generation (RAG), and AI assistants in future phases.

### 8. How are security permissions enforced?
Permissions are enforced at three levels:
1. **JWT Verification**: Validates the user's identity and role claim.
2. **FastAPI Dependencies**: Restricts access to API routes based on user roles (e.g. only Admins can view audit logs).
3. **Database Scoping**: Filters database queries based on the user's role (e.g. Requesters can only view tickets they created).
