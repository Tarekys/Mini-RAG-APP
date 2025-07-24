from fastapi import FastAPI, APIRouter, Depends
from dotenv import load_dotenv
import os
from helpers import config
load_dotenv()

# Define the prefix and tags alawys after the port
base_router = APIRouter(
    prefix="/api/v1",
    tags=["API Version n"]
    )

@base_router.get("/")
async def normal_funtion(app_settings = Depends(config.get_settings)):

    application_info = {
        "name": app_settings.APP_NAME,
        "version": app_settings.APP_VERSION,
        "groq_api_key": "******"
    }
    return {"Welcome": "RESTful API",
            "your application information are" : application_info
            }



