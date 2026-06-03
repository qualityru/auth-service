from fastapi import APIRouter, Depends, status

from api.schemas.auth import MessageResponse
from api.schemas.business import OrderCreateRequest, OrderResponse, OrderUpdateRequest
from api.services.auth import get_current_user
from api.services.business import BusinessService
from infrastructure.db.models.user import User


router = APIRouter(
    prefix="/business",
    tags=["business"],
    dependencies=[Depends(get_current_user)],
)


@router.get("/orders", response_model=list[OrderResponse])
async def list_orders(
    current_user: User = Depends(get_current_user),
    business_service: BusinessService = Depends(BusinessService),
):
    return await business_service.list_orders(current_user)


@router.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    business_service: BusinessService = Depends(BusinessService),
):
    return await business_service.get_order(current_user, order_id)


@router.post(
    "/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED
)
async def create_order(
    data: OrderCreateRequest,
    current_user: User = Depends(get_current_user),
    business_service: BusinessService = Depends(BusinessService),
):
    return await business_service.create_order(current_user, data)


@router.patch("/orders/{order_id}", response_model=OrderResponse)
async def update_order(
    order_id: int,
    data: OrderUpdateRequest,
    current_user: User = Depends(get_current_user),
    business_service: BusinessService = Depends(BusinessService),
):
    return await business_service.update_order(current_user, order_id, data)


@router.delete("/orders/{order_id}", response_model=MessageResponse)
async def delete_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    business_service: BusinessService = Depends(BusinessService),
):
    await business_service.delete_order(current_user, order_id)
    return MessageResponse(message="Order was deleted")
