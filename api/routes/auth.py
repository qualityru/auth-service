from fastapi import APIRouter, Depends, Response

from api.schemas.auth import LoginRequest, MessageResponse, RegisterRequest
from api.schemas.users import UserResponse
from api.services.auth import AuthService, get_current_token, get_current_user
from api.services.user import UserService
from infrastructure.db.models.user import User


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(
    data: RegisterRequest,
    auth_service: AuthService = Depends(AuthService),
):
    user = await auth_service.register(data)
    return UserService.get_profile(user)


@router.post("/login", response_model=MessageResponse)
async def login(
    data: LoginRequest,
    response: Response,
    auth_service: AuthService = Depends(AuthService),
):
    token = await auth_service.login(data)
    response.headers["Authorization"] = f"Bearer {token}"
    return MessageResponse(message="Login successful")


@router.post("/logout", response_model=MessageResponse)
async def logout(
    token: str = Depends(get_current_token),
    user: User = Depends(get_current_user),
    auth_service: AuthService = Depends(AuthService),
):
    await auth_service.revoke_token(token)
    return MessageResponse(message="Logout successful")
