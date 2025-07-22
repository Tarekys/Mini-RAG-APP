from fastapi import FastAPI, APIRouter
from dotenv import load_dotenv
import os
load_dotenv()

# Define the prefix and tags alawys after the port
base_router = APIRouter(
    prefix="/api/v1",
    tags=["Test API Version n"]
    )

@base_router.get("/")
async def normal_funtion():

    application_info = {
        "name": os.getenv('APP_NAME'),
        "version": os.getenv('APP_VERSION'),
    }
    return {"Welcome": "RESTful API",
            "your application information are" : application_info
            }



