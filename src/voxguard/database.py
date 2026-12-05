
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from voxguard.base import Base
from sqlalchemy.orm import sessionmaker

# Load environment variables from .env
load_dotenv()

# Read database configuration
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME")

# Validate required configuration
if not all([DB_USER, DB_PASSWORD, DB_NAME]):
    raise ValueError("Missing required database configuration in .env")

# Construct database URL safely
database_url = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=int(DB_PORT),
    database=DB_NAME,
)

# Create SQLAlchemy engine
engine = create_engine(
    database_url,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)

def test_connection():
    """Verify connectivity with PostgreSQL."""
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT version()"))
            print("Database connected successfully!")
            print(result.scalar())

    except Exception as error:
        print("Database connection failed!")
        print(error)
        raise

def create_tables():
    """Import models and create all database tables."""
    from voxguard import models

    Base.metadata.create_all(bind=engine)
    print("VoxGuard database tables created successfully!")