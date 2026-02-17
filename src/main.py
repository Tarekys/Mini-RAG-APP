from fastapi import FastAPI
from routers import BaseAPI, data
from helpers.database import init_db
from helpers.config import get_settings
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize database
    await init_db()
    yield
    # Shutdown: cleanup if needed
    pass

app = FastAPI(lifespan=lifespan)

app.include_router(BaseAPI.base_router)
app.include_router(data.data_router)
