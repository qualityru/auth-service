from fastapi import APIRouter

from api.routes import access_rules, auth, business, users


api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(access_rules.router)
api_router.include_router(business.router)
