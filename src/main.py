from fastapi import FastAPI

from routers import BaseAPI, Upload_data

app = FastAPI()
app.include_router(BaseAPI.base_router)
app.include_router(Upload_data.data_router)              


