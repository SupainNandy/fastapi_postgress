from fastapi import FastAPI
from app.models import expenses, user
from app.core.db import Base, engine
from app.routers.expenses import expenses_router
from app.routers.users import users_router
from app.routers.auth import auth_router

app = FastAPI(title="Expense & User Management API")

# Create Tables in database
Base.metadata.create_all(bind=engine)

# Include Routers
app.include_router(expenses_router)
app.include_router(users_router)
app.include_router(auth_router)

@app.get("/")
async def root():
    return {"message": "Hello World"}
