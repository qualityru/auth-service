from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api.schemas.auth import LoginRequest, RegisterRequest
from config import settings
from infrastructure.db.database import get_db
from infrastructure.db.models.revoked_token import RevokedToken
from infrastructure.db.models.role import Role
from infrastructure.db.models.user import User


JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 60

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
bearer_scheme = HTTPBearer(auto_error=False)


class AuthService:
    def __init__(self, db: AsyncSession = Depends(get_db)) -> None:
        self.db = db

    @staticmethod
    def hash_password(password: str) -> str:
        return password_context.hash(password)

    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        return password_context.verify(password, hashed_password)

    @staticmethod
    def create_token(user: User) -> str:
        payload = {
            "sub": str(user.id),
            "email": user.email,
            "exp": datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES),
        }
        return jwt.encode(payload, settings.jwt_secret_key, algorithm=JWT_ALGORITHM)

    @staticmethod
    def get_token_from_credentials(
        credentials: HTTPAuthorizationCredentials | None,
    ) -> str:
        if not credentials or credentials.scheme.lower() != "bearer":
            raise HTTPException(
                status_code=401,
                detail="Authorization token is required",
            )
        return credentials.credentials

    async def register(self, data: RegisterRequest) -> User:
        if data.password != data.repeat_password:
            raise HTTPException(status_code=400, detail="Passwords do not match")

        existing_user_result = await self.db.execute(
            select(User).where(User.email == data.email)
        )
        if existing_user_result.scalars().first():
            raise HTTPException(status_code=400, detail="Email is already registered")

        user_role_result = await self.db.execute(
            select(Role).where(Role.name == "user")
        )
        user_role = user_role_result.scalars().first()
        if not user_role:
            raise HTTPException(status_code=500, detail="Default role was not created")

        user = User(
            first_name=data.first_name,
            last_name=data.last_name,
            middle_name=data.middle_name,
            email=data.email,
            hashed_password=self.hash_password(data.password),
            role_id=user_role.id,
            role=user_role,
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def login(self, data: LoginRequest) -> str:
        user_result = await self.db.execute(
            select(User).where(User.email == data.email)
        )
        user = user_result.scalars().first()
        if not user or not self.verify_password(data.password, user.hashed_password):
            raise HTTPException(status_code=401, detail="Invalid email or password")
        if not user.is_active:
            raise HTTPException(status_code=401, detail="User is inactive")
        return self.create_token(user)

    async def revoke_token(self, token: str) -> None:
        revoked_result = await self.db.execute(
            select(RevokedToken).where(RevokedToken.token == token)
        )
        if not revoked_result.scalars().first():
            self.db.add(RevokedToken(token=token))
            await self.db.commit()

    async def get_current_user_by_token(self, token: str) -> User:
        revoked_result = await self.db.execute(
            select(RevokedToken).where(RevokedToken.token == token)
        )
        if revoked_result.scalars().first():
            raise HTTPException(status_code=401, detail="Token was revoked")

        try:
            payload = jwt.decode(
                token,
                settings.jwt_secret_key,
                algorithms=[JWT_ALGORITHM],
            )
            user_id = int(payload["sub"])
        except (jwt.PyJWTError, KeyError, ValueError):
            raise HTTPException(status_code=401, detail="Invalid token")

        user_result = await self.db.execute(
            select(User).options(selectinload(User.role)).where(User.id == user_id)
        )
        user = user_result.scalars().first()
        if not user or not user.is_active:
            raise HTTPException(status_code=401, detail="User is not active")
        return user


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    service: AuthService = Depends(AuthService),
) -> User:
    token = AuthService.get_token_from_credentials(credentials)
    return await service.get_current_user_by_token(token)


def get_current_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> str:
    return AuthService.get_token_from_credentials(credentials)
