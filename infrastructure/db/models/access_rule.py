from sqlalchemy import Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.db.database import Base


class AccessRule(Base):
    __tablename__ = "access_rules"
    __table_args__ = (
        UniqueConstraint("role_id", "element_id", name="uq_access_rule_role_element"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)
    element_id: Mapped[int] = mapped_column(
        ForeignKey("business_elements.id"), nullable=False
    )
    read_permission: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    read_all_permission: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    create_permission: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    update_permission: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    update_all_permission: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    delete_permission: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    delete_all_permission: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    role = relationship("Role", back_populates="access_rules")
    element = relationship("BusinessElement", back_populates="access_rules")
