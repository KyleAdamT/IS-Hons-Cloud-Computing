# Import date and datetime types.
# date is used for booking dates, while datetime is used for timestamps
# such as when a record was created or uploaded.
from datetime import date, datetime

# Import Pydantic classes used to create and configure schemas.
from pydantic import BaseModel, Field, ConfigDict

# EQUIPMENT SCHEMAS

# EquipmentBase contains the fields that are common to most
# equipment-related operations.

# BaseModel is provided by Pydantic and allows us to validate
# the data that is sent to our API.
class EquipmentBase(BaseModel):

    # Equipment name must be a string.
    # min_length=1 prevents an empty name.
    # max_length=120 prevents the name from being too long.
    name: str = Field(..., min_length=1, max_length=120)

    # Equipment category must also be a non-empty string.
    category: str = Field(..., min_length=1, max_length=80)

    # Quantity must be an integer.
    # The default quantity is 0.
    # ge=0 means the quantity cannot be negative.
    quantity: int = Field(default=0, ge=0)

    # Status is stored as a string.
    # If no status is provided, it will automatically be "available".
    status: str = Field(default="available")

    # Location is optional.
    # The | None means the value can either be a string or None.
    location: str | None = None

    # Purchase cost is optional.
    # If a value is provided, it must be 0 or greater.
    purchase_cost: float | None = Field(default=None, ge=0)


# EquipmentCreate is used when creating new equipment.

# It inherits all the fields and validation rules from EquipmentBase.
class EquipmentCreate(EquipmentBase):
    """Schema for POST requests."""
    pass

# EquipmentUpdate is used when updating existing equipment.

# All fields are optional because a user may only want to
# update one or two pieces of information.
class EquipmentUpdate(BaseModel):

    # Equipment name can be updated, but cannot be empty
    # and cannot exceed 120 characters.
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=120
    )

    # Equipment category can be updated.
    category: str | None = Field(
        default=None,
        min_length=1,
        max_length=80
    )

    # Quantity can be updated but cannot be negative.
    quantity: int | None = Field(default=None, ge=0)

    # Status can be changed when updating equipment.
    status: str | None = None

    # Location can be changed or set to None.
    location: str | None = None

    # Purchase cost can be changed.
    # It cannot be a negative value.
    purchase_cost: float | None = Field(default=None, ge=0)


# EquipmentRead is used when returning equipment information
# from the API, such as with a GET request.
class EquipmentRead(EquipmentBase):

    # Unique ID of the equipment record.
    equipID: int

    # Stores the date and time when the equipment record was created.
    created_at: datetime

    # Allows Pydantic to create this schema directly from
    # SQLAlchemy model objects.
    
    # This is useful when returning database records through FastAPI.
    model_config = ConfigDict(from_attributes=True)



# BOOKING SCHEMAS


# BookingBase contains the common fields used by booking schemas.
class BookingBase(BaseModel):

    # ID of the equipment being booked.
    # gt=0 means the equipment ID must be greater than 0.
    equipmentID: int = Field(..., gt=0)

    # Name of the researcher making the booking.
    # It must contain at least one character.
    researcher_name: str = Field(
        ...,
        min_length=1,
        max_length=120
    )

    # Email address of the researcher.
    # This is currently validated as a string with a maximum length.
    researcher_email: str = Field(
        ...,
        min_length=1,
        max_length=80
    )

    # Date on which the booking starts.
    booking_start_date: date

    # Date on which the booking ends.
    booking_end_date: date

    # Optional explanation of why the equipment is being booked.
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

    # ID of the equipment that the document belongs to.
    # The ID must be greater than 0.
    equipment_id: int = Field(..., gt=0)

    # Name of the uploaded file.
    # It cannot be empty and cannot exceed 255 characters.
    file_name: str = Field(
        ...,
        min_length=1,
        max_length=255
    )

    # Type/format of the uploaded file.
    # For example: application/pdf.
    content_type: str = Field(
        ...,
        min_length=1,
        max_length=120
    )

    # Size of the uploaded file.
    # The value cannot be negative.
    file_size: int = Field(..., ge=0)

    # Location/key used to identify where the file is stored.
    # It cannot be empty and cannot exceed 500 characters.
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

    # Allows the document to be associated with different equipment.
    equipment_id: int | None = Field(default=None, gt=0)

    # Allows the file name to be changed.
    file_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
    )

    # Allows the file's content type to be changed.
    content_type: str | None = Field(
        default=None,
        min_length=1,
        max_length=120,
    )

    # Allows the file size to be updated.
    # The size cannot be negative.
    file_size: int | None = Field(
        default=None,
        ge=0
    )

    # Allows the storage location/key to be updated.
    storage_key: str | None = Field(
        default=None,
        min_length=1,
        max_length=500,
    )


# DocumentRead is used when returning document information
# from the API in response to a GET request.
class DocumentRead(DocumentBase):

    # Unique ID of the document.
    id: int

    # Date and time when the document was uploaded.
    uploaded_at: datetime

    # Allows Pydantic to create the response schema directly
    # from a SQLAlchemy database model.
    model_config = ConfigDict(from_attributes=True)
    