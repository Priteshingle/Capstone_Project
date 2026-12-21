
from contextlib import asynccontextmanager
from app.database.indexes import create_indexes
from fastapi import FastAPI

from app.core.config import settings
from app.database.mongodb import (
    connect_mongodb,close_mongodb
)



@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_mongodb()
    await create_indexes()
    yield
    await close_mongodb()


app = FastAPI(
    title="Capstone Project",
    lifespan=lifespan
)


@app.get("/")
async def root():
    return {
        "message": "Enterprise AI Assistant API is running"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy"
    }
