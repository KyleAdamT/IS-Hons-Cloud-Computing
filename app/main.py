from contextlib import asynccontextmanager
from http.client import HTTPException

from fastapi import Depends, FastAPI, status
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Equipment, Booking, Document
from app.schemas import EquipmentCreate, EquipmentRead, EquipmentUpdate

@asynccontextmanager
async def lifespan(app: FastAPI):
    # load database modles on startup and create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    yield
    # shutdowb

app = FastAPI(lifespan=lifespan)

@app.get("/")
def read_root():
    return {"status": "healthy"}

# GET /equipment - list all equipment
@app.get("/equipment", response_model=list[EquipmentRead])
def list_equipment(
    skip: int = 0,  # How many items to skip (pagination)
    limit: int = 100,  # Max items to return
    category: str | None = None,  # Optional filter by category
    status_filter: str | None = None,  # Optional filter by status
    db: Session = Depends(get_db),
):
    # Start with a query on the Equipment table
    query = db.query(Equipment)
    # If category is provided, filter by it
    if category:
        query = query.filter(Equipment.category == category)
    # If status_filter is provided, filter by it
    if status_filter:
        query = query.filter(Equipment.status == status_filter)
    # Apply skip and limit (like SQL OFFSET and LIMIT)
    # Then execute the query with .all() and return the list
    return query.offset(skip).limit(limit).all()


# POST /equipment - create new equipment
@app.post(
    "/equipment",
    response_model=EquipmentRead,
    status_code=status.HTTP_201_CREATED,
)
def create_equipment(
    payload: EquipmentCreate,
    db: Session = Depends(get_db)):
    # payload.model_dump() converts the Pydantic object to a dictionary
# Then ** unpacks it as keyword arguments to Equipment()
    equipment = Equipment(**payload.model_dump())
    # Add the object to the session (marks it for saving)
    db.add(equipment)
    # Commit writes the changes to the database
    db.commit()
    # Refresh gets the auto-generated fields (id, created_at) from the database
    db.refresh(equipment)
    # Return the complete equipment object (with id and created_at)
    return equipment

# GET /equipment/{equipment_id} - get one specific equipment
@app.get("/equipment/{equipment_id}", response_model=EquipmentRead)
def get_equipment(
    equipment_id: int,
    db: Session = Depends(get_db)):
    # Query Equipment table, filter by id, get first result
    equipment = db.query(Equipment).filter(Equipment.equipID == equipment_id).first()
    # If nothing found, return 404 error
    if not equipment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Equipment {equipment_id} not found"
        )
    # Found it, return the equipment object
    return equipment


# PUT /equipment/{equipment_id} - update equipment
@app.put("/equipment/{equipment_id}", response_model=EquipmentRead)
def update_equipment(
    equipment_id: int,
    payload: EquipmentUpdate,
    db: Session = Depends(get_db)):
    # Find the equipment
    equipment = db.query(Equipment).filter(Equipment.equipID == equipment_id).first()
    # If not found, return 404
    if not equipment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Equipment {equipment_id} not found"
        )
    # model_dump(exclude_unset=True) only returns fields the user actually provided
    # For example, if they only sent {"quantity": 5}, this only returns that
    # Then setattr() sets each attribute on the equipment object
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(equipment, field, value)
    # Save changes
    db.commit()
    # Refresh to get the latest data from database
    db.refresh(equipment)
    return equipment

# DELETE /equipment/{equipment_id} - delete equipment
@app.delete(
    "/equipment/{equipment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_equipment(
    equipment_id: int,
    db: Session = Depends(get_db)):
    # Find the equipment
    # Find the equipment
    equipment = db.query(Equipment).filter(Equipment.equipID == equipment_id).first()
    # If not found, return 404
    if not equipment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Equipment {equipment_id} not found"
        )
    # Delete it from the session
    db.delete(equipment)
    # Commit to database
    db.commit()
    # Return None (status 204 means "No Content")
    return None

