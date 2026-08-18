from datetime import datetime, timezone
from sqlalchemy import Integer, String, Float, DateTime
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class Equipment(Base):  # Inherits from Base defined in database.py
    __tablename__ = "equipment"  # Equipment table created in postgres database

    # id: unique identifier, primary key for relational database
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    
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