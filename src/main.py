from fastapi import FastAPI
from routers import BaseAPI, Upload_data
from motor.motor_asyncio import AsyncIOMotorClient
from helpers.config import get_settings

app = FastAPI()

@app.on_event("startup")
async def startup_db_client():

    app_settings = get_settings()

    app.mongo_connection = AsyncIOMotorClient(app_settings.MONGODB_URL)
    app.db_client = app.mongo_connection[app_settings.MONGODB_DATABASE]

@app.on_event("shutdown")
async def shutdown_db_client():
    app.mongo_connection.close()
 
app.include_router(BaseAPI.base_router)
app.include_router(Upload_data.data_router)              
