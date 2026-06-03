from pydantic import BaseModel, EmailStr, Field


class UserResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    middle_name: str | None
    email: EmailStr
    role: str
    is_active: bool

    model_config = {"from_attributes": True}


class UserUpdateRequest(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    middle_name: str | None = Field(default=None, max_length=100)
