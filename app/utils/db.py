from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

_engine = None
_Session = None

def get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine(
            os.getenv("DATABASE_URL"),
            pool_size=10, max_overflow=5, pool_pre_ping=True
        )
    return _engine

def get_session():
    global _Session
    if _Session is None:
        _Session = sessionmaker(bind=get_engine())
    return _Session() 
