import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.v1.router import router as api_v1_router

app = FastAPI(
    title="SupportFlow AI",
    description="Enterprise Service Management & Ticket Intelligence API",
    version="1.0.0"
)

# Set CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    # Ensure upload directory exists
    if not os.path.exists(settings.UPLOAD_DIR):
        os.makedirs(settings.UPLOAD_DIR)

@app.get("/api/v1/health", tags=["health"])
def health_check():
    return {"status": "ok"}

# Include v1 router
app.include_router(api_v1_router, prefix="/api/v1")
