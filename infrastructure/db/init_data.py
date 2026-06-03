from passlib.context import CryptContext
from sqlalchemy import select

from infrastructure.db.database import SessionLocal
from infrastructure.db.models.access_rule import AccessRule
from infrastructure.db.models.business_element import BusinessElement
from infrastructure.db.models.role import Role
from infrastructure.db.models.user import User


password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def seed_database() -> None:
    async with SessionLocal() as db:
        existing_role = await db.execute(select(Role))
        if existing_role.scalars().first():
            return

        roles = {
            "admin": Role(name="admin"),
            "manager": Role(name="manager"),
            "user": Role(name="user"),
        }
        db.add_all(roles.values())
        await db.flush()

        elements = {
            "orders": BusinessElement(
                code="orders",
                name="Orders",
                description="Mock orders",
            ),
        }
        db.add_all(elements.values())
        await db.flush()

        db.add_all(
            [
                User(
                    first_name="Admin",
                    last_name="User",
                    middle_name=None,
                    email="admin@example.com",
                    hashed_password=password_context.hash("string"),
                    role_id=roles["admin"].id,
                ),
                User(
                    first_name="Manager",
                    last_name="User",
                    middle_name=None,
                    email="manager@example.com",
                    hashed_password=password_context.hash("string"),
                    role_id=roles["manager"].id,
                ),
                User(
                    first_name="User",
                    last_name="User",
                    middle_name=None,
                    email="user@example.com",
                    hashed_password=password_context.hash("string"),
                    role_id=roles["user"].id,
                ),
            ]
        )

        db.add_all(
            [
                _full_access_rule(
                    roles["admin"].id,
                    elements["orders"].id,
                ),
                AccessRule(
                    role_id=roles["manager"].id,
                    element_id=elements["orders"].id,
                    read_all_permission=True,
                    create_permission=True,
                    update_permission=True,
                    delete_permission=True,
                ),
                AccessRule(
                    role_id=roles["user"].id,
                    element_id=elements["orders"].id,
                    read_permission=True,
                    create_permission=True,
                    update_permission=True,
                    delete_permission=True,
                ),
            ]
        )

        await db.commit()


def _full_access_rule(role_id: int, element_id: int) -> AccessRule:
    return AccessRule(
        role_id=role_id,
        element_id=element_id,
        read_permission=True,
        read_all_permission=True,
        create_permission=True,
        update_permission=True,
        update_all_permission=True,
        delete_permission=True,
        delete_all_permission=True,
    )
