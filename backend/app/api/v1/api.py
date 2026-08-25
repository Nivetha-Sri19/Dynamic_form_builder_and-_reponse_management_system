from fastapi import APIRouter

from app.api.v1.endpoints import auth, users, forms, responses, dashboard, reports, admin

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(forms.router, prefix="/forms", tags=["Forms"])
api_router.include_router(responses.router, prefix="/responses", tags=["Responses"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
api_router.include_router(reports.router, prefix="/reports", tags=["Reports"])
api_router.include_router(admin.router, prefix="/admin", tags=["Admin"])
