from fastapi import APIRouter, Depends, UploadFile, status, Request
from fastapi.responses import JSONResponse
import aiofiles
import logging
from helpers.config import get_settings, Settings
from models import ResponseMessages
from controllers import DataController, ProcessController
from .schemes.data import ProcessRequest
from models.ProjectModel import ProjectModel
from models.ChunkModel import ChunkModel

from models.db_schemes import DataChunk

logger = logging.getLogger("uvicorn.error") # عشان نستخدمه في تسجيل الأخطاء محدش يشوفها من المستخدم - غير الادمن للنظام

data_router = APIRouter(
    prefix="/api/v1/upload_data",
    tags=["upload_data"],
)

@data_router.post("/upload/{project_id}")
async def upload_data(request:Request, project_id: str, file: UploadFile,
                        app_settings: Settings = Depends(get_settings)):
    

    # create project if not exist
    project_model = ProjectModel(db_client = request.app.db_client)

    project = await project_model.get_or_insert_project(
                     project_id = project_id
                     )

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
    
    file_path, file_id = DataController().generate_unique_filepath(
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
        content={"Message": ResponseMessages.FILE_UPLOADED_SUCCESSFULLY.value,
        "file_id": file_id
        # "project_id": str(project.id)
        }
        
    )

@data_router.post("/process/{project_id}")
async def process_data_endpoint(request:Request, project_id: str, process_request: ProcessRequest):

    file_id = process_request.file_id
    chunk_size = process_request.chunk_size
    overlap_size = process_request.overlap
    do_reset = process_request.do_reset

    # عشان تخزين chunks using ChunkModel with project id
    # so we need to make sure the project id exists in the db
    project_model = ProjectModel(db_client = request.app.db_client)
    project = await project_model.get_or_insert_project(
                     project_id = project_id
                     )


    process_controller = ProcessController(project_id = project_id)

    file_content = process_controller.get_file_content(file_id = file_id)

    file_chunks = process_controller.process_file_content(
        file_id= file_id,
        file_content= file_content,
        chunk_size=chunk_size,
        overlap_size=overlap_size
    )

    if file_chunks is None or len(file_chunks) == 0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"Message": ResponseMessages.FILE_PROCESSING_FAILED.value}
        )
    # return file_chunks

    file_chunks_records = [
        DataChunk(
            chunk_text = chunk.page_content,
            chunk_metadata = chunk.metadata,
            chunk_order = i+1,
            chunk_project_id = project.id
        )
        for i, chunk in enumerate(file_chunks) ]

    chunk_model = ChunkModel(db_client = request.app.db_client)

    if do_reset ==1:
        _= await chunk_model.delete_chunks_by_projectid(
            project_id = project.id
            )

    records_count = await chunk_model.insert_many_data_chunks(
        chunks = file_chunks_records,
        batch_size = 100
    )

    return JSONResponse(
        content={"Message": ResponseMessages.FILE_PROCESSING_SUCCESS.value,
        "chunks_count": records_count,

        "file_chunks": [
            {"page_content": chunk.page_content, "metadata": chunk.metadata}
            for chunk in file_chunks ]
        }
    )