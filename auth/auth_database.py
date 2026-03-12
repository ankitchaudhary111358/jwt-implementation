from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

DATABASE_URL= "postgresql://postgres:12345@localhost:5432/taskdb"

#connection
engine=create_engine(DATABASE_URL)

#Session
SessionLocal=sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=engine
)

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

Base=declarative_base()


       



