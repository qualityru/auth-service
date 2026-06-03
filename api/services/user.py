from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from api.schemas.users import UserResponse, UserUpdateRequest
from api.services.auth import AuthService
from infrastructure.db.database import get_db
from infrastructure.db.models.user import User


class UserService:
    def __init__(self, db: AsyncSession = Depends(get_db)) -> None:
        self.db = db

    @staticmethod
    def get_profile(user: User) -> UserResponse:
        return UserService._to_response(user)

    async def update_profile(
        self,
        user: User,
        data: UserUpdateRequest,
    ) -> UserResponse:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(user, field, value)
        await self.db.commit()
        await self.db.refresh(user)
        return self._to_response(user)

    async def delete_profile(self, user: User, token: str) -> None:
        user.is_active = False
        await AuthService(self.db).revoke_token(token)
        await self.db.commit()

    @staticmethod
    def _to_response(user: User) -> UserResponse:
        return UserResponse(
            id=user.id,
            first_name=user.first_name,
            last_name=user.last_name,
            middle_name=user.middle_name,
            email=user.email,
            role=user.role.name,
            is_active=user.is_active,
        )
