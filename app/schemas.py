# Import date and datetime types.
# date is used for booking dates, while datetime is used for timestamps.
from datetime import date, datetime

# Import Pydantic classes used to create and configure schemas.
from pydantic import BaseModel, Field, ConfigDict

# EQUIPMENT SCHEMAS
# EquipmentBase contains the fields that are common to most
# equipment-related operations.

# BaseModel is provided by Pydantic and allows us to validate
# the data that is sent to our API.
class EquipmentBase(BaseModel):

    name: str = Field(..., min_length=1, max_length=120)

    category: str = Field(..., min_length=1, max_length=80)

    quantity: int = Field(default=0, ge=0)

    status: str = Field(default="available")

    location: str | None = None

    purchase_cost: float | None = Field(default=None, ge=0)


# EquipmentCreate is used when creating new equipment.
# It inherits all the fields and validation rules from EquipmentBase.
class EquipmentCreate(EquipmentBase):
    """Schema for POST requests."""
    pass

# All fields are optional because a user may only want to
# update one or two pieces of information.
class EquipmentUpdate(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=120
    )

    category: str | None = Field(
        default=None,
        min_length=1,
        max_length=80
    )

    quantity: int | None = Field(default=None, ge=0)

    status: str | None = None

    location: str | None = None

    purchase_cost: float | None = Field(default=None, ge=0)


# EquipmentRead is used when returning equipment information
# from the API, such as with a GET request.
class EquipmentRead(EquipmentBase):

    equipID: int

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)



# BOOKING SCHEMAS
# BookingBase contains the common fields used by booking schemas.
class BookingBase(BaseModel):

    equipmentID: int = Field(..., gt=0)

    researcher_name: str = Field(
        ...,
        min_length=1,
        max_length=120
    )

    researcher_email: str = Field(
        ...,
        min_length=1,
        max_length=80
    )

    booking_start_date: date

    booking_end_date: date

    booking_purpose: str | None = Field(
        default=None,
        max_length=120
    )


# BookingCreate is used when creating a new booking.
# It inherits all fields from BookingBase.
class BookingCreate(BookingBase):
    """Schema for POST requests."""
    pass


# BookingUpdate is used when updating an existing booking.

# All fields are optional so that the user can update
# only the information they need to change.
class BookingUpdate(BaseModel):

    # Allows the equipment associated with a booking to be changed.
    # The ID must be greater than 0.
    equipmentID: int | None = Field(default=None, gt=0)

    # Allows the researcher's name to be changed.
    researcher_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=120,
    )

    # Allows the researcher's email to be changed.
    researcher_email: str | None = Field(
        default=None,
        min_length=1,
        max_length=80,
    )

    # Allows the booking start date to be changed.
    booking_start_date: date | None = None

    # Allows the booking end date to be changed.
    booking_end_date: date | None = None

    # Allows the purpose of the booking to be changed.
    booking_purpose: str | None = Field(
        default=None,
        max_length=120,
    )


# BookingRead is used when returning booking information
# from the API in response to a GET request.
class BookingRead(BookingBase):

    # Unique ID of the booking.
    bookingID: int

    # Date and time when the booking record was created.
    created_at: datetime

    # Allows Pydantic to read data directly from SQLAlchemy
    # model attributes when returning database records.
    model_config = ConfigDict(from_attributes=True)


# DOCUMENT SCHEMAS
# DocumentBase contains the common fields used for documents
# stored in the system.
class DocumentBase(BaseModel):

    equipment_id: int = Field(..., gt=0)

    file_name: str = Field(
        ...,
        min_length=1,
        max_length=255
    )

    content_type: str = Field(
        ...,
        min_length=1,
        max_length=120
    )

    file_size: int = Field(..., ge=0)

    storage_key: str = Field(
        ...,
        min_length=1,
        max_length=500
    )

# DocumentCreate is used when uploading/creating a new document.
# It inherits all fields and validation rules from DocumentBase.
class DocumentCreate(DocumentBase):
    """Schema for POST requests."""
    pass


# DocumentUpdate is used when updating an existing document.
# All fields are optional because the user may only want
# to update certain document information.
class DocumentUpdate(BaseModel):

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

    file_size: int | None = Field(
        default=None,
        ge=0
    )

    storage_key: str | None = Field(
        default=None,
        min_length=1,
        max_length=500,
    )


# DocumentRead is used when returning document information
# from the API in response to a GET request.
class DocumentRead(DocumentBase):

    id: int

    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)
