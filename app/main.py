from contextlib import asynccontextmanager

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
def list_equipment(db: Session = Depends(get_db)):
    pass


# POST /equipment - create new equipment
@app.post(
    "/equipment",
    response_model=EquipmentRead,
    status_code=status.HTTP_201_CREATED,
)
def create_equipment(
    payload: EquipmentCreate,
    db: Session = Depends(get_db),
):
    pass

# GET /equipment/{equipment_id} - get one specific equipment
@app.get("/equipment/{equipment_id}", response_model=EquipmentRead)
def get_equipment(
    equipment_id: int,
    db: Session = Depends(get_db),
):
    pass


# PUT /equipment/{equipment_id} - update equipment
@app.put("/equipment/{equipment_id}", response_model=EquipmentRead)
def update_equipment(
    equipment_id: int,
    payload: EquipmentUpdate,
    db: Session = Depends(get_db),
):
    pass

# DELETE /equipment/{equipment_id} - delete equipment
@app.delete(
    "/equipment/{equipment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_equipment(
    equipment_id: int,
    db: Session = Depends(get_db),
):
    pass

