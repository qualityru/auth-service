from fastapi import Depends, HTTPException

from api.schemas.business import OrderCreateRequest, OrderResponse, OrderUpdateRequest
from api.services.access_rules import AccessRuleService
from infrastructure.db.models.user import User


class BusinessService:
    orders = [
        {"id": 1, "title": "Office chairs", "owner_id": 2},
        {"id": 2, "title": "Laptop delivery", "owner_id": 3},
    ]
    next_order_id = 3

    def __init__(
        self,
        access_rule_service: AccessRuleService = Depends(AccessRuleService),
    ) -> None:
        self.access_rule_service = access_rule_service

    async def list_orders(self, user: User) -> list[OrderResponse]:
        can_read_anything = await self.access_rule_service.has_access(
            user,
            "orders",
            "read",
            user.id,
        )
        if not can_read_anything:
            raise HTTPException(status_code=403, detail="Forbidden")

        visible_orders = []
        for order in self.orders:
            can_read_order = await self.access_rule_service.has_access(
                user,
                "orders",
                "read",
                order["owner_id"],
            )
            if can_read_order:
                visible_orders.append(order)

        return [OrderResponse(**order) for order in visible_orders]

    async def get_order(
        self,
        user: User,
        order_id: int,
    ) -> OrderResponse:
        order = self._get_order(order_id)
        await self.access_rule_service.require_access(
            user,
            "orders",
            "read",
            order["owner_id"],
        )
        return OrderResponse(**order)

    async def create_order(
        self,
        user: User,
        data: OrderCreateRequest,
    ) -> OrderResponse:
        await self.access_rule_service.require_access(user, "orders", "create")
        order = {
            "id": self.next_order_id,
            "title": data.title,
            "owner_id": user.id,
        }
        type(self).next_order_id += 1
        self.orders.append(order)
        return OrderResponse(**order)

    async def update_order(
        self,
        user: User,
        order_id: int,
        data: OrderUpdateRequest,
    ) -> OrderResponse:
        order = self._get_order(order_id)
        await self.access_rule_service.require_access(
            user,
            "orders",
            "update",
            order["owner_id"],
        )
        order["title"] = data.title
        return OrderResponse(**order)

    async def delete_order(self, user: User, order_id: int) -> None:
        order = self._get_order(order_id)
        await self.access_rule_service.require_access(
            user,
            "orders",
            "delete",
            order["owner_id"],
        )
        type(self).orders = [item for item in self.orders if item["id"] != order_id]

    @classmethod
    def _get_order(cls, order_id: int) -> dict:
        for order in cls.orders:
            if order["id"] == order_id:
                return order
        raise HTTPException(status_code=404, detail="Order was not found")
