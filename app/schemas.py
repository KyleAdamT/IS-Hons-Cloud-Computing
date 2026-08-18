from datetime import date, datetime

from pydantic import BaseModel, Field, ConfigDict



# EQUIPMENT SCHEMAS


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

    name: str | None = Field(default=None, min_length=1, max_length=120)
    category: str | None = Field(default=None, min_length=1, max_length=80)
    quantity: int | None = Field(default=None, ge=0)
    status: str | None = None
    location: str | None = None
    purchase_cost: float | None = Field(default=None, ge=0)


class EquipmentRead(EquipmentBase):
    """Schema for GET responses."""

    equipID: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)



# BOOKING SCHEMAS


class BookingBase(BaseModel):
    equipmentID: int = Field(..., gt=0)
    researcher_name: str = Field(..., min_length=1, max_length=120)
    researcher_email: str = Field(..., min_length=1, max_length=80)
    booking_start_date: date
    booking_end_date: date
    booking_purpose: str | None = Field(default=None, max_length=120)


class BookingCreate(BookingBase):
    """Schema for POST requests."""
    pass


class BookingUpdate(BaseModel):
    """Schema for PUT requests. All fields are optional."""

    equipmentID: int | None = Field(default=None, gt=0)
    researcher_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=120,
    )
    researcher_email: str | None = Field(
        default=None,
        min_length=1,
        max_length=80,
    )
    booking_start_date: date | None = None
    booking_end_date: date | None = None
    booking_purpose: str | None = Field(
        default=None,
        max_length=120,
    )


class BookingRead(BookingBase):
    """Schema for GET responses."""

    bookingID: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)



# DOCUMENT SCHEMAS


class DocumentBase(BaseModel):
    equipment_id: int = Field(..., gt=0)
    file_name: str = Field(..., min_length=1, max_length=255)
    content_type: str = Field(..., min_length=1, max_length=120)
    file_size: int = Field(..., ge=0)
    storage_key: str = Field(..., min_length=1, max_length=500)


class DocumentCreate(DocumentBase):
    """Schema for POST requests."""
    pass


class DocumentUpdate(BaseModel):
    """Schema for PUT requests. All fields are optional."""

    equipment_id: int | None = Field(default=None, gt=0)
    file_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
    )
    content_type: str | None = Field(
        default=None,
        min_length=1,
        max_length=120,
    )
    file_size: int | None = Field(default=None, ge=0)
    storage_key: str | None = Field(
        default=None,
        min_length=1,
        max_length=500,
    )


class DocumentRead(DocumentBase):
    """Schema for GET responses."""

    id: int
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)