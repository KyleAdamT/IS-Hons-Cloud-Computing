import os
import boto3
from botocore.exceptions import ClientError
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# grabs the DATABASE_URL from the environment variables, if it doesn't exist, defaults to a local SQLite database
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    DATABASE_URL = "sqlite:///./equipment.db"

#creates a SQLAlchemy engine using the DATABASE_URL, with pool_pre_ping to check connections before using them

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# creates a session factory that will be used to create new database sessions. 
# autocommit=False means that changes won't be automatically committed to the database, 
# and autoflush=False means that changes won't be automatically flushed to the database before queries are executed.

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# S3 Configuration

S3_ENDPOINT_URL = os.getenv("S3_ENDPOINT_URL", "http://localhost:8333")
BUCKET_NAME = os.getenv("S3_BUCKET_NAME", "equipment-documents")

# Creates an S3 client using the boto3 library
s3_client = boto3.client(
    "s3",
    endpoint_url=S3_ENDPOINT_URL,
    aws_access_key_id=os.getenv("S3_ACCESS_KEY", "admin"),
    aws_secret_access_key=os.getenv("S3_SECRET_KEY", "admin"),
    region_name=os.getenv("S3_REGION", "us-east-1"),
)

# Ensures that the specified S3 bucket exists. If it doesn't, it creates the bucket.

def ensure_bucket_exists():
    try:
        s3_client.head_bucket(Bucket=BUCKET_NAME)
    except ClientError as error:
        error_code = error.response.get("Error", {}).get("Code")
        if error_code in {"404", "NoSuchBucket"}:
            s3_client.create_bucket(Bucket=BUCKET_NAME)
        else:
            raise


class Base(DeclarativeBase):
    pass

# Dependency to get a database session.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()