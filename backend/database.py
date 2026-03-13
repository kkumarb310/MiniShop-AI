from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# This creates a file called minishop.db on your computer
DATABASE_URL = "sqlite:///./minishop.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# All models will inherit from this Base
Base = declarative_base()


def get_db():
    """Give a database session to each request"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()