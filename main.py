from fastapi import FastAPI
from routers import BaseAPI

app = FastAPI()
app.include_router(BaseAPI.base_router)
                    


