from fastapi import APIRouter, Depends

from api.schemas.auth import MessageResponse
from api.schemas.users import UserResponse, UserUpdateRequest
from api.services.auth import get_current_token, get_current_user
from api.services.user import UserService
from infrastructure.db.models.user import User


router = APIRouter(
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(get_current_user)],
)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return UserService.get_profile(current_user)


@router.patch("/me", response_model=UserResponse)
async def update_me(
    data: UserUpdateRequest,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(UserService),
):
    return await user_service.update_profile(current_user, data)


@router.delete("/me", response_model=MessageResponse)
async def delete_me(
    token: str = Depends(get_current_token),
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(UserService),
):
    await user_service.delete_profile(current_user, token)
    return MessageResponse(message="User was deactivated")
