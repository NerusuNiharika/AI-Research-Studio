import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

load_dotenv()

# Set DATABASE_URL to a PostgreSQL database in production.
# Without it, a local SQLite file is used (fine on your own computer).
DATABASE_URL = os.getenv("DATABASE_URL") or "sqlite:///./research_app.db"

# Hosts give "postgres://" or "postgresql://"; name the installed driver explicitly
for prefix in ("postgres://", "postgresql://"):
    if DATABASE_URL.startswith(prefix):
        DATABASE_URL = "postgresql+psycopg2://" + DATABASE_URL[len(prefix):]
        break

connect_args = {}

if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

# pool_pre_ping replaces connections the server has closed
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)

print(f"Database in use: {engine.dialect.name}")

# Create database session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for all database models
Base = declarative_base()
