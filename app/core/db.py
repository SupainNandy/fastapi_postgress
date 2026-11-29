import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# .env file load karein
load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql+psycopg://postgres:password@localhost:5432/fastapi_db"
)

# 1. Create Engine (Postgres me connect_args ki zaroorat nahi hoti)
engine = create_engine(DATABASE_URL)

# 2. SessionLocal
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. Base (Models banane ke liye)
Base = declarative_base()

# 4. Dependency (Routes me DB session inject karne ke liye)
def get_db():
    db = SessionLocal()
    #return db
    try:
        #this give session to the fastapi
        yield db
    finally:
        #db close is importent
        db.close()

