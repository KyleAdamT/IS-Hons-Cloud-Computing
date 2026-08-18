from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class EquipmentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    category: str = Field(..., min_length=1, max_length=80)
    quantity: int = Field(default=0, ge=0)
    status: str = Field(default="available")
    location: str | None = None
    purchase_cost: float | None = Field(default=None, ge=0)


class EquipmentCreate(EquipmentBase):
    """Schema for POST requests."""
    pass


class EquipmentUpdate(BaseModel):
    """Schema for PUT requests. All fields are optional."""

    name: str | None = None
    category: str | None = None
    quantity: int | None = Field(default=None, ge=0)
    status: str | None = None
    location: str | None = None
    purchase_cost: float | None = Field(default=None, ge=0)


class EquipmentRead(EquipmentBase):
    """Schema for GET responses."""

    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

    #any change