from fastapi import FastAPI
from app.database import Base, engine
from app.routers import courses

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Course Students API")

app.include_router(courses.router)