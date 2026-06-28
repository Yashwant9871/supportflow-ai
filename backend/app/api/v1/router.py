from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.tickets import router as tickets_router
from app.api.v1.queues import router as queues_router
from app.api.v1.categories import router as categories_router
from app.api.v1.sla import router as sla_router
from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.analytics_intel import router as analytics_intel_router
from app.api.v1.audit import router as audit_router
from app.api.v1.users import router as users_router
from app.api.v1.notifications import router as notifications_router

router = APIRouter()

router.include_router(auth_router)
router.include_router(tickets_router)
router.include_router(queues_router)
router.include_router(categories_router)
router.include_router(sla_router)
router.include_router(dashboard_router)
router.include_router(analytics_router)
router.include_router(analytics_intel_router)
router.include_router(audit_router)
router.include_router(users_router)
router.include_router(notifications_router)
