from fastapi import FastAPI, APIRouter, Depends, UploadFile
from helpers import config
from controllers import DataController

data_router = APIRouter(
    prefix="/api/v1/data",
    tags=["data"],  # أو ["api v1"] فقط
)

@data_router.post("/upload/{project_id}")
async def upload_data(project_id: str, file: UploadFile,
                        app_settings = Depends(config.get_settings)):
    """
    Endpoint to upload data - مواصفات معينة للملفات التي ترفع مثل النوع و الحجم
    """
    # validate the file type and size 
    is_valid, result_signal = DataController().validate_uploaded_data(file=file)
    """
    - 2 variable because return 2 values from validate_uploaded_data fun in DataController.py
        False, {message}
        False, {message}
        True, {message}
    """
    return{
        "result_signal" : result_signal,
    }

