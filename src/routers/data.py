from fastapi import FastAPI, APIRouter, Depends, UploadFile, status
from fastapi.responses import JSONResponse
import os
import aiofiles
import logging
from helpers.config import get_settings, Settings
from models import ResponseMessages
from controllers import DataController

logger = logging.getLogger("uvicorn.error") # عشان نستخدمه في تسجيل الأخطاء محدش يشوفها من المستخدم - غير الادمن للنظام

data_router = APIRouter(
    prefix="/api/v1/data",
    tags=["data"],
)

@data_router.post("/upload/{project_id}")
async def upload_data(project_id: str, file: UploadFile,
                        app_settings: Settings = Depends(get_settings)):
    
    # validate the file properties
    is_valid, result_signal = DataController().validate_uploaded_data(file=file)
    """ 2 variable because return 2 values from validate_uploaded_data fun in DataController.py
        False or True, {message}
    """
    if not is_valid:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"Message": ResponseMessages.FILE_UPLOADED_FAILED.value},
        )
    
    file_path = DataController().generate_unique_filename(
        original_filename = file.filename, # file.filename => اسم الملف الفعلي
        project_id = project_id
        )

    try:
        async with aiofiles.open(file_path, "wb") as f:
            while chunk := await file.read(app_settings.FILE_CHUNK_SIZE):
                await f.write(chunk)

    except Exception as e:

        logger.error(f"Error at file {file.filename} for project {project_id}: {e}")
        
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"Message": ResponseMessages.FILE_UPLOADED_FAILED.value}
        )
    
    return JSONResponse(
        content={"Message": ResponseMessages.FILE_UPLOADED_SUCCESSFULLY.value},
    )

    
    