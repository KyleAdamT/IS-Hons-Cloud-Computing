from datetime import date, datetime, timezone
from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

#EQUIPMENT TABLE

class Equipment(Base):  # Inherits from Base defined in database.py
    __tablename__ = "equipment"  # Equipment table created in postgres database

    # id: unique identifier, primary key for relational database
    equipID: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    
    # name: required string (up to 120 chars), name of the equipment, indexed for searching
    name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    
    # category: required string (up to 80 chars) - e.g., "camera", "drone"
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    
    # quantity: amount of individual pieces of this equipment, defaults to 0 if not specified
    quantity: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # status: current state of the equipment, defaults to "available"
    status: Mapped[str] = mapped_column(String(40), default="available", nullable=False)
    
    # location: where the piece of equipment is located (optional - can be None if not specified)
    location: Mapped[str | None] = mapped_column(String(120), nullable=True)
    
    # purchase_cost: how much the piece of equipment costs (optional, nullable means can be empty)
    purchase_cost: Mapped[float | None] = mapped_column(Float, nullable=True)
    
    # created_at: timestamp when this record was created (auto-set to now)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),  # lambda creates a function that runs when creating a record
        nullable=False,
    )

#BOOKING TABLE

class Booking(Base):  # Inherits from Base defined in database.py
    __tablename__ = "bookings"  # Bookings table created in postgres database

    # id: unique identifier, primary key for relational database
    bookingID: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    
    # equipmentID: foreign key referencing the Equipment table
    equipmentID: Mapped[int] = mapped_column(Integer, ForeignKey("equipment.equipID"), nullable=False)
    
    # researcher_name: required string (up to 120 chars), name of the researcher, indexed for searching
    researcher_name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    
    # researcher_email: required string (up to 80 chars), email of the researcher
    researcher_email: Mapped[str] = mapped_column(String(80), nullable=False)
    
    # booking_start_date: the date when the equipment is booked
    booking_start_date: Mapped[date] = mapped_column(Date, default=date.today, nullable=False)
    
    # booking_end_date: the date when the equipment booking ends
    booking_end_date: Mapped[date] = mapped_column(Date, default=date.today, nullable=False)
    
    # booking_purpose: the reason for the equipment booking (optional - can be None if not specified)
    booking_purpose: Mapped[str | None] = mapped_column(String(120), nullable=True)
    
    # created_at: timestamp when this record was created (auto-set to now)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),  # lambda creates a function that runs when creating a record
        nullable=False,
    )

#DOCUMENT TABLE

class Document(Base): # Inherits from Base defined in database.py
    __tablename__ = "documents" # Documents table created in postgres database

    # id: unique identifier, primary key for relational database
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # equipment_id: foreign key referencing the Equipment table
    equipment_id: Mapped[int] = mapped_column(ForeignKey("equipment.equipID"), nullable=False, index=True)

    #file_name: name of the document file, required string (up to 255 chars)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)

    #content_type: MIME type of the document file, required string (up to 120 chars)
    content_type: Mapped[str] = mapped_column(String(120), nullable=False)

    #file_size: size of the document file in bytes, required integer (must be >= 0)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)

    #storage_key: unique key used to store the document in S3, required string (up to 500 chars)
    storage_key: Mapped[str] = mapped_column(String(500), nullable=False, unique=True)
    
    #uploaded_at: timestamp when this record was created (auto-set to now)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)