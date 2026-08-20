import uuid
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile, status
from fastapi.responses import StreamingResponse

from sqlalchemy.orm import Session

from app.database import Base, engine, get_db, s3_client, BUCKET_NAME, ensure_bucket_exists
from app.models import Equipment, Booking, Document
from app.schemas import EquipmentCreate, EquipmentRead, EquipmentUpdate, BookingCreate, BookingRead, BookingUpdate, DocumentCreate, DocumentRead, DocumentUpdate

@asynccontextmanager
async def lifespan(app: FastAPI):
    # load database modles on startup and create tables if they don't exist.
    Base.metadata.create_all(bind=engine)
    yield
    # shutdown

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

# ============================================================
# BOOKING ENDPOINTS
# ============================================================

# POST /bookings - create a new booking
@app.post(
    "/bookings",
    response_model=BookingRead,
    status_code=status.HTTP_201_CREATED,
)
def create_booking(
    payload: BookingCreate,
    db: Session = Depends(get_db)):
    # Confirm the equipment being booked actually exists first
    equipment = db.query(Equipment).filter(Equipment.equipID == payload.equipmentID).first()
    if not equipment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipment not found"
        )
    # Check for an overlapping booking on the same equipment.
    # Two date ranges overlap if one starts before the other ends,
    # in both directions — this is the core "no double-booking" rule.
    overlap = db.query(Booking).filter(
        Booking.equipmentID == payload.equipmentID,
        Booking.booking_start_date <= payload.booking_end_date,
        Booking.booking_end_date >= payload.booking_start_date,
    ).first()
    if overlap:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Equipment is already booked for an overlapping date range"
        )
    # payload.model_dump() converts the Pydantic object to a dictionary
    # Then ** unpacks it as keyword arguments to Booking()
    booking = Booking(**payload.model_dump())
    # Add the object to the session (marks it for saving)
    db.add(booking)
    # Commit writes the changes to the database
    db.commit()
    # Refresh gets the auto-generated fields (bookingID, created_at) from the database
    db.refresh(booking)
    # Return the complete booking object
    return booking


# GET /bookings - list all bookings
@app.get("/bookings", response_model=list[BookingRead])
def list_bookings(
    db: Session = Depends(get_db)):
    # Return every booking currently in the table
    return db.query(Booking).all()

# PUT /bookings/{booking_id} - update bookings
@app.put("/bookings/{booking_id}", response_model=BookingRead)
def update_booking(
    booking_id: int,
    payload: BookingUpdate,
    db: Session = Depends(get_db)):
    # Find the equipment
    booking = db.query(Booking).filter(Booking.bookingID == booking_id).first()
    # If not found, return 404
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Booking {booking_id} not found"
        )
    # model_dump(exclude_unset=True) only returns fields the user actually provided
    # For example, if they only sent {"quantity": 5}, this only returns that
    # Then setattr() sets each attribute on the booking object
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(booking, field, value)
    # Save changes
    db.commit()
    # Refresh to get the latest data from database
    db.refresh(booking)
    return booking

# DELETE /bookings/{booking_id} - cancel a booking
@app.delete(
    "/bookings/{booking_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db)):
    # Find the booking
    booking = db.query(Booking).filter(Booking.bookingID == booking_id).first()
    # If not found, return 404
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Booking {booking_id} not found"
        )
    # Delete it from the session — there's no "cancelled" flag on this model,
    # so cancelling just removes the row. This also means a cancelled
    # booking's dates immediately become free again for the overlap check above.
    db.delete(booking)
    # Commit to database
    db.commit()
    # Return None (status 204 means "No Content")
    return None


# ============================================================
# DOCUMENT ENDPOINTS
# ============================================================

# POST /equipment/{equipment_id}/documents - upload a document for equipment
@app.post(
    "/equipment/{equipment_id}/documents",
    response_model=DocumentRead,
    status_code=status.HTTP_201_CREATED,
)
def upload_document(
    equipment_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)):
    # Confirm the equipment exists before attaching a document to it
    equipment = db.query(Equipment).filter(Equipment.equipID == equipment_id).first()
    if not equipment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipment not found"
        )
    # Make sure the SeaweedFS bucket exists before we try to upload to it
    ensure_bucket_exists()
    # Read the uploaded file's bytes into memory once, so we can both
    # measure its size and send it to SeaweedFS
    contents = file.file.read()
    # Build a unique storage key so two uploads with the same filename
    # never overwrite each other in the bucket
    storage_key = f"{equipment_id}/{uuid.uuid4()}_{file.filename}"
    # Upload the actual file bytes to SeaweedFS via the S3-compatible client
    s3_client.put_object(
        Bucket=BUCKET_NAME,
        Key=storage_key,
        Body=contents,
        ContentType=file.content_type,
    )
    # Create the metadata row — only metadata goes in Postgres,
    # the actual file bytes live in SeaweedFS
    document = Document(
        equipment_id=equipment_id,
        file_name=file.filename,
        content_type=file.content_type,
        file_size=len(contents),
        storage_key=storage_key,
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return document


# GET /equipment/{equipment_id}/documents - list documents for equipment
@app.get("/equipment/{equipment_id}/documents", response_model=list[DocumentRead])
def list_documents(
    equipment_id: int,
    db: Session = Depends(get_db)):
    # Return every document row linked to this equipment_id
    return db.query(Document).filter(Document.equipment_id == equipment_id).all()


# GET /documents/{document_id}/download - download a stored document
@app.get("/documents/{document_id}/download")
def download_document(
    document_id: int,
    db: Session = Depends(get_db)):
    # Find the document's metadata row
    document = db.query(Document).filter(Document.id == document_id).first()
    # If not found, return 404
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found"
        )
    # Fetch the actual file bytes from SeaweedFS using the stored key
    obj = s3_client.get_object(Bucket=BUCKET_NAME, Key=document.storage_key)
    # Stream the file back to the client rather than loading it all into
    # memory first — obj["Body"] is a readable stream
    return StreamingResponse(
        obj["Body"],
        media_type=document.content_type,
        headers={"Content-Disposition": f'attachment; filename="{document.file_name}"'},
    )

# PUT /documents/{document_id} - update documents
@app.put("/documents/{document_id}", response_model=DocumentRead)
def update_document(
    document_id: int,
    payload: DocumentUpdate,
    db: Session = Depends(get_db)):
    # Find the equipment
    document = db.query(Document).filter(Document.id == document_id).first()
    # If not found, return 404
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found"
        )
    # model_dump(exclude_unset=True) only returns fields the user actually provided
    # For example, if they only sent {"quantity": 5}, this only returns that
    # Then setattr() sets each attribute on the document object
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(document, field, value)
    # Save changes
    db.commit()
    # Refresh to get the latest data from database
    db.refresh(document)
    return document

# DELETE /documens/{document_id} - delete a stored document
@app.delete(
    "/documents/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db)):
    # Find the document
    document = db.query(Document).filter(Document.id == document_id).first()
    # If not found, return 404
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document {document_id} not found"
        )
    # Delete it from the session
    db.delete(document)
    # Commit to database
    db.commit()
    # Return None (status 204 means "No Content")
    return None