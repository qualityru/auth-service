from fastapi import APIRouter, Depends, status

from api.schemas.access_rules import (
    AccessRuleCreateRequest,
    AccessRuleResponse,
    AccessRuleUpdateRequest,
)
from api.schemas.auth import MessageResponse
from api.services.access_rules import AccessRuleService
from api.services.auth import get_current_user
from infrastructure.db.models.user import User


router = APIRouter(
    prefix="/access/rules",
    tags=["access rules"],
    dependencies=[Depends(get_current_user)],
)


@router.get("", response_model=list[AccessRuleResponse])
async def list_rules(
    current_user: User = Depends(get_current_user),
    access_rule_service: AccessRuleService = Depends(AccessRuleService),
):
    return await access_rule_service.list_rules(current_user)


@router.get("/{rule_id}", response_model=AccessRuleResponse)
async def get_rule(
    rule_id: int,
    current_user: User = Depends(get_current_user),
    access_rule_service: AccessRuleService = Depends(AccessRuleService),
):
    return await access_rule_service.get_rule(current_user, rule_id)


# @router.post("", response_model=AccessRuleResponse, status_code=status.HTTP_201_CREATED)
# async def create_rule(
#     data: AccessRuleCreateRequest,
#     current_user: User = Depends(get_current_user),
#     access_rule_service: AccessRuleService = Depends(AccessRuleService),
# ):
#     return await access_rule_service.create_rule(current_user, data)


@router.patch("/{rule_id}", response_model=AccessRuleResponse)
async def update_rule(
    rule_id: int,
    data: AccessRuleUpdateRequest,
    current_user: User = Depends(get_current_user),
    access_rule_service: AccessRuleService = Depends(AccessRuleService),
):
    return await access_rule_service.update_rule(current_user, rule_id, data)


# @router.delete("/{rule_id}", response_model=MessageResponse)
# async def delete_rule(
#     rule_id: int,
#     current_user: User = Depends(get_current_user),
#     access_rule_service: AccessRuleService = Depends(AccessRuleService),
# ):
#     await access_rule_service.delete_rule(current_user, rule_id)
#     return MessageResponse(message="Access rule was deleted")
