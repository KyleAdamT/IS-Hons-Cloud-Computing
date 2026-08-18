from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    # load database modles on startup and create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    yield
    # shutdowb

app = FastAPI(lifespan=lifespan)

@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}