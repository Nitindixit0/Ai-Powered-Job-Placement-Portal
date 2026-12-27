
from fastapi import APIRouter

from app.api.v1.endpoints import (
    health,
    users,
    companies,
    jobs,
    applications,
    admin,
)

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(users.router)
api_router.include_router(companies.router)
api_router.include_router(jobs.router)
api_router.include_router(applications.router)
api_router.include_router(admin.router)