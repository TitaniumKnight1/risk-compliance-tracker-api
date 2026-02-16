from fastapi import APIRouter

from app.api.audit import router as audit_router
from app.api.auth import router as auth_router
from app.api.controls import router as controls_router
from app.api.evidence import router as evidence_router
from app.api.health import router as health_router
from app.api.risks import router as risks_router
from app.api.tasks import router as tasks_router
from app.api.users import router as users_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(users_router, prefix="/users", tags=["users"])
api_router.include_router(risks_router, prefix="/risks", tags=["risks"])
api_router.include_router(controls_router, prefix="/controls", tags=["controls"])
api_router.include_router(evidence_router, prefix="/evidence", tags=["evidence"])
api_router.include_router(tasks_router, prefix="/tasks", tags=["tasks"])
api_router.include_router(audit_router, prefix="/audit", tags=["audit"])
