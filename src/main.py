from fastapi import FastAPI
from routers import BaseAPI, data

app = FastAPI()
app.include_router(BaseAPI.base_router)
app.include_router(data.data_router)              


