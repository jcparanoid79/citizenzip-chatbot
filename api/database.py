from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from urllib.parse import quote_plus

# Use environment variable for database URL or default to SQLite for development
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./citizen_chatbot.db")

# For PostgreSQL, we need to handle special characters in password
if DATABASE_URL.startswith("postgresql://"):
    # Parse the URL and encode password if needed
    from urllib.parse import urlparse
    url = urlparse(DATABASE_URL)
    if url.password:
        encoded_password = quote_plus(url.password)
        DATABASE_URL = f"{url.scheme}://{url.username}:{encoded_password}@{url.hostname}:{url.port}{url.path}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite://") else {})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """Create all database tables"""
    Base.metadata.create_all(bind=engine)