from pydantic import BaseModel, Field


class OrderResponse(BaseModel):
    id: int
    title: str
    owner_id: int


class OrderCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=150)


class OrderUpdateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=150)
