# Deployment Guide

SupportFlow AI is containerized using **Docker** and orchestrated locally or in production via **Docker Compose**.

---

## 1. Local & Production Stack Overview

The deployment consists of 4 core services defined in `docker-compose.yml`:

```
   [ Client Browser ]
           │
           │ HTTP (Port 3000)
           ▼
┌───────────────────────┐
│     supportflow-web   │ (React Vite Frontend)
└───────────────────────┘
           │
           │ REST API requests (Port 8000)
           ▼
┌───────────────────────┐
│     supportflow-api   │ (FastAPI backend server)
└───────────────────────┘
      │          │
      │          │ Cache & Rate limits (Port 6379)
      │          ▼
      │   ┌──────────────┐
      │   │  redis:7     │ (supportflow-redis)
      │   └──────────────┘
      │
      ▼ DB queries (Port 5432)
┌──────────────┐
│  postgres:16 │ (supportflow-postgres)
└──────────────┘
```

---

## 2. Configuration & Environment Variables

Create `.env` inside the root folder. Templates:

```ini
# --- PostgreSQL Config ---
POSTGRES_USER=supportflow
POSTGRES_PASSWORD=supportflow
POSTGRES_DB=supportflow
POSTGRES_PORT=5432

# --- Backend Config ---
DATABASE_URL=postgresql://supportflow:supportflow@postgres:5432/supportflow
REDIS_URL=redis://redis:6379/0
SECRET_KEY=generate-a-secure-32-character-token-string-here
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=480
CORS_ORIGINS=["http://localhost:3000","http://localhost:5173"]
UPLOAD_DIR=/app/uploads

# --- Frontend Config ---
VITE_API_URL=http://localhost:8000/api/v1
```

---

## 3. Database Migrations & Seeding

The backend container runs migrations and seeds the database automatically on startup (`docker-entrypoint.sh` runs inside `backend/Dockerfile`):

### Running Migrations Manually
To apply database schema migrations from the host machine:
```bash
cd backend
alembic upgrade head
```

### Seeding the Database
To populate tables with default queues, categories, SLAs, users, and ticket volumes:
```bash
cd backend
python -m app.seed
```

---

## 4. Production Security Hardening

For production environments, ensure you apply these guidelines:

### Reverse Proxy & SSL (Nginx / Caddy)
Configure Nginx as a reverse proxy, mapping SSL certificates (Let's Encrypt) and forwarding headers:
```nginx
server {
    listen 443 ssl;
    server_name supportflow.company.com;

    ssl_certificate /etc/letsencrypt/live/supportflow.company.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/supportflow.company.com/privkey.pem;

    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Database Backups
Schedule daily pg_dump cron tasks to back up the PostgreSQL volume:
```bash
docker exec -t supportflow-postgres pg_dumpall -c -U supportflow > /backup/db_$(date +%F).sql
```
