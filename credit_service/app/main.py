from fastapi import FastAPI

from app.database import Base, engine
import app.models
from app.routers import users, plans, analytics

app = FastAPI(title="Credit Service API")

Base.metadata.create_all(bind=engine)

app.include_router(users.router)
app.include_router(plans.router)
app.include_router(analytics.router)

@app.get("/")
def root():
    return {"message": "API is running"}


