from fastapi import FastAPI
from app.routers import organizations, buildings, activities
from app.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Organizations Catalog API")

app.include_router(organizations.router)
app.include_router(buildings.router)
app.include_router(activities.router)