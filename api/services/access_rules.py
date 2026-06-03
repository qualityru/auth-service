from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api.schemas.access_rules import (
    AccessRuleCreateRequest,
    AccessRuleResponse,
    AccessRuleUpdateRequest,
)
from infrastructure.db.database import get_db
from infrastructure.db.models.access_rule import AccessRule
from infrastructure.db.models.business_element import BusinessElement
from infrastructure.db.models.role import Role
from infrastructure.db.models.user import User


class AccessRuleService:
    def __init__(self, db: AsyncSession = Depends(get_db)) -> None:
        self.db = db

    @staticmethod
    def require_admin(user: User) -> None:
        if user.role.name != "admin":
            raise HTTPException(
                status_code=403,
                detail="Only admin can manage access rules",
            )

    async def has_access(
        self,
        user: User,
        element_code: str,
        action: str,
        owner_id: int | None = None,
    ) -> bool:
        element_result = await self.db.execute(
            select(BusinessElement).where(BusinessElement.code == element_code)
        )
        element = element_result.scalars().first()
        if not element:
            raise HTTPException(
                status_code=404,
                detail="Business element was not found",
            )

        rule_result = await self.db.execute(
            select(AccessRule).where(
                AccessRule.role_id == user.role_id,
                AccessRule.element_id == element.id,
            )
        )
        rule = rule_result.scalars().first()
        if not rule:
            return False

        if action == "create":
            return rule.create_permission

        own_permission = getattr(rule, f"{action}_permission")
        all_permission = getattr(rule, f"{action}_all_permission")
        if all_permission:
            return True
        return bool(own_permission and owner_id == user.id)

    async def require_access(
        self,
        user: User,
        element_code: str,
        action: str,
        owner_id: int | None = None,
    ) -> None:
        has_access = await self.has_access(user, element_code, action, owner_id)
        if not has_access:
            raise HTTPException(status_code=403, detail="Forbidden")

    async def list_rules(self, user: User) -> list[AccessRuleResponse]:
        self.require_admin(user)
        rules_result = await self.db.execute(
            select(AccessRule)
            .options(selectinload(AccessRule.role), selectinload(AccessRule.element))
            .order_by(AccessRule.id)
        )
        return [self._to_response(rule) for rule in rules_result.scalars().all()]

    async def get_rule(
        self,
        user: User,
        rule_id: int,
    ) -> AccessRuleResponse:
        self.require_admin(user)
        rule = await self._get_rule_or_404(rule_id)
        return self._to_response(rule)

    async def create_rule(
        self,
        user: User,
        data: AccessRuleCreateRequest,
    ) -> AccessRuleResponse:
        self.require_admin(user)
        await self._ensure_role_and_element_exist(data.role_id, data.element_id)
        rule = AccessRule(**data.model_dump())
        self.db.add(rule)
        try:
            await self.db.commit()
        except IntegrityError:
            await self.db.rollback()
            raise HTTPException(
                status_code=400,
                detail="Rule for this role and element already exists",
            )

        rule = await self._get_rule_or_404(rule.id)
        return self._to_response(rule)

    async def update_rule(
        self,
        user: User,
        rule_id: int,
        data: AccessRuleUpdateRequest,
    ) -> AccessRuleResponse:
        self.require_admin(user)
        rule = await self._get_rule_or_404(rule_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(rule, field, value)
        await self.db.commit()
        rule = await self._get_rule_or_404(rule_id)
        return self._to_response(rule)

    async def delete_rule(self, user: User, rule_id: int) -> None:
        self.require_admin(user)
        rule = await self._get_rule_or_404(rule_id)
        await self.db.delete(rule)
        await self.db.commit()

    async def _get_rule_or_404(self, rule_id: int) -> AccessRule:
        rule_result = await self.db.execute(
            select(AccessRule)
            .options(selectinload(AccessRule.role), selectinload(AccessRule.element))
            .where(AccessRule.id == rule_id)
        )
        rule = rule_result.scalars().first()
        if not rule:
            raise HTTPException(status_code=404, detail="Access rule was not found")
        return rule

    async def _ensure_role_and_element_exist(
        self,
        role_id: int,
        element_id: int,
    ) -> None:
        role_result = await self.db.execute(select(Role).where(Role.id == role_id))
        if not role_result.scalars().first():
            raise HTTPException(status_code=404, detail="Role was not found")

        element_result = await self.db.execute(
            select(BusinessElement).where(BusinessElement.id == element_id)
        )
        if not element_result.scalars().first():
            raise HTTPException(
                status_code=404,
                detail="Business element was not found",
            )

    @staticmethod
    def _to_response(rule: AccessRule) -> AccessRuleResponse:
        return AccessRuleResponse(
            id=rule.id,
            role_id=rule.role_id,
            element_id=rule.element_id,
            role_name=rule.role.name,
            element_code=rule.element.code,
            read_permission=rule.read_permission,
            read_all_permission=rule.read_all_permission,
            create_permission=rule.create_permission,
            update_permission=rule.update_permission,
            update_all_permission=rule.update_all_permission,
            delete_permission=rule.delete_permission,
            delete_all_permission=rule.delete_all_permission,
        )
