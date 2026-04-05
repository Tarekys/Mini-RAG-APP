from fastapi import APIRouter, Depends, UploadFile, status, Request, File
from fastapi.responses import JSONResponse
import aiofiles
import logging
import os
from helpers.config import get_settings, Settings
from helpers.dependencies import get_db_session
from sqlalchemy.ext.asyncio import AsyncSession
from models import ResponseMessages
from controllers import DataController, ProcessController, NLPController
from .schemes.data import ProcessRequest
from models.ProjectModel import ProjectModel
from models.ChunkModel import ChunkModel
from models.DataSourceModel import DataSourceModel

from models.enums import SourceTypeEnum
from models.db_schemes.data_chunk import DataChunk
from models.db_schemes.data_source import DataSource

logger = logging.getLogger("uvicorn.error") # عشان نستخدمه في تسجيل الأخطاء محدش يشوفها من المستخدم - غير الادمن للنظام

data_router = APIRouter(
    prefix="/api/v1/upload_data",
    tags=["upload_data"],
)

#===========================================
# 1) API Endpoint to Upload Data "POST"
#===========================================
@data_router.post("/upload/{project_id}")
async def upload_data(project_id: int,
                        file: UploadFile = File(...),
                        db_session: AsyncSession = Depends(get_db_session),
                        app_settings: Settings = Depends(get_settings)):
    

    # create project if not exist
    project_model = ProjectModel(db_session=db_session)

    project = await project_model.get_or_insert_project(project_id = project_id)

    # validate the file properties
    is_valid, result_signal = DataController().validate_uploaded_data(file=file)
    """
        2 variable because return 2 values from validate_uploaded_data fun in DataController.py:
                1. False or True
                2. {message}
    """
    if not is_valid:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"Message": result_signal},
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

    ## store data source info in database
    source_model = DataSourceModel(db_session=db_session)

    # create/insert data source record
    data_source = DataSource(
                source_project_id = project.project_id,
                source_type = SourceTypeEnum.FILE.value,
                source_name = file_id,
                source_size = os.path.getsize(file_path)
            )
    source_record = await source_model.insert_data_source(data_source=data_source)

    return JSONResponse(
        content={
            "Message": ResponseMessages.FILE_UPLOADED_SUCCESSFULLY.value,
            "file_id": file_id,  # return actual file name 
            "source_id": str(source_record.source_id),  # DB id if needed by client
        }
    )

#===========================================
# 2) API Endpoint to Process Data "POST"
#===========================================
@data_router.post("/process/{project_id}")
async def process_data_endpoint(request: Request,
                                project_id: int,
                                process_request: ProcessRequest,
                                db_session: AsyncSession = Depends(get_db_session)):

    chunk_size = process_request.chunk_size
    overlap_size = process_request.overlap
    do_reset = process_request.do_reset

    ## عشان تخزين chunks using ChunkModel with project id
    ## so we need to make sure the project id exists in the db
    project_model = ProjectModel(db_session=db_session)

    project = await project_model.get_or_insert_project(project_id = project_id)

    nlp_controller = NLPController(
        vectordb_client = request.app.vectordb_client,
        embedding_client = request.app.embedding_client,
        generation_client = request.app.generation_client,
        template_parser = request.app.template_parser
        )
    
    source_model = DataSourceModel(db_session=db_session)

    project_files_ids = {}
     
    if process_request.file_id:
        source_record = await source_model.get_sources_record(
            source_project_id = project.project_id,
            source_name = process_request.file_id
            )

        if source_record is None:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"Message": ResponseMessages.FILE_NOT_FOUND.value}
            )
        
        project_files_ids = {source_record.source_id : source_record.source_name}

    else:
        project_files = await source_model.get_all_project_sources(
            source_project_id = project.project_id,
            source_type = SourceTypeEnum.FILE.value
            )

        project_files_ids = {
            file.source_id : file.source_name
            for file in project_files
            }

    if len(project_files_ids) == 0:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"Message": ResponseMessages.FILE_NOT_FOUND.value}
        )
    
    process_controller = ProcessController(project_id = project_id)

    records_count = 0
    files_count = 0

    chunk_model = ChunkModel(db_session=db_session)

    if do_reset == 1:
        # delete associated vectors collection
        collection_name = nlp_controller.create_collection_name(project_id=project.project_id)

        _ = await request.app.vectordb_client.delete_collection(collection_name=collection_name)

        # delete associated chunks
        _ = await chunk_model.delete_chunks_by_projectid(
            project_id=project.project_id
        )

    for source_id, file_id in project_files_ids.items(): # كدة هيلف على dict
        
        file_content = process_controller.get_file_content(file_id = file_id)

        if file_content is None or len(file_content) == 0:
            # add logs message
            logger.error(f"Warning: while processing files, file {file_id} not found")
            continue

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

        file_chunks_records = [
            DataChunk(
                chunk_text = chunk.page_content,
                chunk_metadata = chunk.metadata,
                chunk_order = i+1,
                chunk_project_id = project.project_id,
                chunk_source_id = source_id
            )
            for i, chunk in enumerate(file_chunks) ]

        records_count += await chunk_model.insert_many_data_chunks(
            chunks = file_chunks_records, batch_size = 100
            )
        files_count += 1

    return JSONResponse(
        content={"Message": ResponseMessages.FILE_PROCESSING_SUCCESS.value,
        "inserted_count": records_count,
        "processed_files": files_count,
        # return file_chunks
        "file_chunks": [ 
            {"page_content": chunk.page_content, "metadata": chunk.metadata}
            for chunk in file_chunks ]
        }
    )

#===========================================
# 3) API Endpoint to Get Project Sources "GET"
#===========================================
@data_router.get("/sources/{project_id}")
async def get_project_sources_endpoint(project_id: int,
                                       db_session: AsyncSession = Depends(get_db_session)):
    """Get all data sources for a specific project with their total chunks"""
    
    project_model = ProjectModel(db_session=db_session)
    project = await project_model.get_or_insert_project(project_id=project_id)
    
    source_model = DataSourceModel(db_session=db_session)
    sources_with_counts = await source_model.get_project_sources(source_project_id=project.project_id)
    
    if not sources_with_counts:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"Message": ResponseMessages.FILE_NOT_FOUND.value}
        )
    
    return [
        {
            "id": source.source_id,
            "source_type": source.source_type,
            "source_name": source.source_name,
            "source_size_mb": round(source.source_size / (1024 * 1024), 2) if source.source_size else 0,
            "source_pushed_at": source.created_at.isoformat(),
            "total_chunks": total_chunks
        }
        for source, total_chunks in sources_with_counts
    ]

#===========================================
# 4) API Endpoint to Get All Projects "GET"
#===========================================
@data_router.get("/projects")
async def get_all_projects_endpoint(db_session: AsyncSession = Depends(get_db_session)):

    source_model = DataSourceModel(db_session=db_session)
    sources_with_counts = await source_model.get_all_sources_with_chunks()
    
    if not sources_with_counts:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"Message": "No sources found"}
        )
    
    return [
        {
            "id": source.source_id,
            "project_id": project_id,
            "source_type": source.source_type,
            "source_name": source.source_name,
            "source_size_mb": round(source.source_size / (1024 * 1024), 2) if source.source_size else 0,
            "source_pushed_at": source.created_at.isoformat(),
            "total_chunks": total_chunks
        }
        for source, project_id, total_chunks in sources_with_counts
    ]