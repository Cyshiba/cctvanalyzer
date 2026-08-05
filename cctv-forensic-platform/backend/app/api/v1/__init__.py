"""
API Router for v1 endpoints
"""
from fastapi import APIRouter

from .auth import router as auth_router
from .users import router as users_router
from .cases import router as cases_router
from .evidence import router as evidence_router
from .frames import router as frames_router
from .analysis import router as analysis_router
from .enhancement import router as enhancement_router
from .chat import router as chat_router
from .reports import router as reports_router
from .admin import router as admin_router
from .providers import router as providers_router

router = APIRouter()

# Include all routers
router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
router.include_router(users_router, prefix="/users", tags=["Users"])
router.include_router(cases_router, prefix="/cases", tags=["Cases"])
router.include_router(evidence_router, prefix="/evidence", tags=["Evidence"])
router.include_router(frames_router, prefix="/frames", tags=["Frames"])
router.include_router(analysis_router, prefix="/analysis", tags=["Analysis"])
router.include_router(enhancement_router, prefix="/enhancement", tags=["Enhancement"])
router.include_router(chat_router, prefix="/chat", tags=["AI Chat"])
router.include_router(reports_router, prefix="/reports", tags=["Reports"])
router.include_router(admin_router, prefix="/admin", tags=["Admin"])
router.include_router(providers_router, prefix="/providers", tags=["AI Providers"])
