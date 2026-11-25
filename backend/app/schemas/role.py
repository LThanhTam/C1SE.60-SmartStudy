from typing import Optional
from pydantic import BaseModel, ConfigDict
from app.models.role import RoleEnum


class RoleBase(BaseModel):
    name: RoleEnum
    description: Optional[str] = None


class RoleResponse(RoleBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
