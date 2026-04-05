from fastapi import APIRouter, Depends, status, Request
from fastapi.responses import JSONResponse
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from tqdm import tqdm

from helpers.dependencies import get_db_session
from routers.schemes.nlp import PushRequest, SearchRequest

from models.ChunkModel import ChunkModel
from models.ProjectModel import ProjectModel
from controllers import NLPController

logger = logging.getLogger("uvicorn.error")

nlp_router = APIRouter(
    prefix="/api/v1/nlp",
    tags=["nlp"],
)

@nlp_router.post("/index/push/{project_id}") 
async def nlp_index_push(request: Request, project_id: int, push_request: PushRequest,
                        db_session: AsyncSession = Depends(get_db_session)): # الاتصال بقاعدة البيانات
    
    project_model = ProjectModel(db_session=db_session)

    chunk_model = ChunkModel(db_session=db_session)

    project = await project_model.get_or_insert_project(project_id=project_id)

    if not project:
        return JSONResponse(
            status_code = status.HTTP_400_BAD_REQUEST,
            content = {"signal": "project not found"}
        )
    
    nlp_controller = NLPController(
        embedding_client = request.app.embedding_client,
        vectordb_client = request.app.vectordb_client,
        generation_client = request.app.generation_client,
        template_parser = request.app.template_parser
    )
    has_records = True
    page_no = 1
    inserted_items_count = 0
    idx = 0

    # create collection if not exists
    collection_name = nlp_controller.create_collection_name(project_id = project.project_id)

    _ = await request.app.vectordb_client.create_collection(
        collection_name= collection_name,
        embedding_size= request.app.embedding_client.embedding_size,
        do_reset= push_request.do_reset,
    )

    # setup batching
    total_chunks_count = await chunk_model.get_total_chunks_count(project_id= project.project_id) # total count of chunks
    progress_bar = tqdm(total=total_chunks_count, desc="Vector Indexing", position=0)


    while has_records:
        page_chunks = await chunk_model.get_chunks_by_project_id(project_id= project.project_id, page_no=page_no)
        if len(page_chunks):
            page_no += 1

        if not page_chunks or len(page_chunks) == 0:
            has_records = False
            break

        chunk_ids = [chunk.chunk_id for chunk in page_chunks]
        
        is_inserted = await nlp_controller.index_into_vector_db(
            project = project,
            chunks = page_chunks,
            chunk_ids = chunk_ids
        )

        if not is_inserted:
            return JSONResponse(
                status_code = status.HTTP_400_BAD_REQUEST,
                content = {"signal": "insert into vector db failed"}
            )

        progress_bar.update(len(page_chunks))
        inserted_items_count += len(page_chunks)

    return JSONResponse(
                status_code = status.HTTP_200_OK,
                content = {
                    "signal": "insert into vector db success",
                    "inserted_count": inserted_items_count
                    }
            )    
         

        
@nlp_router.get("/index/info/{project_id}") 
async def get_project_info(request: Request, project_id: int,
                        db_session: AsyncSession = Depends(get_db_session)):
    
    project_model = ProjectModel(db_session=db_session)

    project = await project_model.get_or_insert_project(project_id=project_id)

    nlp_controller = NLPController(
        embedding_client = request.app.embedding_client,
        vectordb_client = request.app.vectordb_client,
        generation_client = request.app.generation_client,
        template_parser = request.app.template_parser
    )

    collection_info = await nlp_controller.get_vector_db_collection_info(project=project)

    return JSONResponse(
        status_code = status.HTTP_200_OK,
        content = {
            "signal": "get collection info success",
            "collection_info": collection_info
            }
    )

@nlp_router.post("/index/search/{project_id}") 
async def search_project_info(request: Request, project_id: int, search_request: SearchRequest,
                        db_session: AsyncSession = Depends(get_db_session)):
    
    project_model = ProjectModel(db_session=db_session)

    project = await project_model.get_or_insert_project(project_id=project_id)

    nlp_controller = NLPController(
        vectordb_client = request.app.vectordb_client,
        embedding_client = request.app.embedding_client,
        generation_client = request.app.generation_client,
        template_parser = request.app.template_parser
    )

    results = await nlp_controller.search_vector_db_collection(
        project = project,
        text = search_request.query,
        limit = search_request.limit
    )

    if results is None:
        return JSONResponse(
            status_code = status.HTTP_404_NOT_FOUND,
            content = {"signal": f"Collection for project {project_id} not found. Please index the project first using POST /index/push/{project_id}"}
        )

    if not results:
        return JSONResponse(
            status_code = status.HTTP_400_BAD_REQUEST,
            content = {"signal": "search failed"}
        )
    return JSONResponse(
        status_code = status.HTTP_200_OK,
        content = {
            "signal": "search success",
            "results": [

                result.dict() for result in results
            ]
            }
    )

@nlp_router.post("/index/answer/{project_id}")
async def answer_rag(request: Request, project_id: int, search_request: SearchRequest,
                        db_session: AsyncSession = Depends(get_db_session)):
    
    project_model = ProjectModel(db_session=db_session)

    project = await project_model.get_or_insert_project(project_id=project_id)

    nlp_controller = NLPController(
        vectordb_client=request.app.vectordb_client,
        generation_client=request.app.generation_client,
        embedding_client=request.app.embedding_client,
        template_parser=request.app.template_parser,
    )

    answer, full_prompt, chat_history = await nlp_controller.answer_rag_query(
        project=project,
        text=search_request.query,
        limit=search_request.limit,
    )

    if not answer:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"signal": "Answer Failed"}
        )       
    
    return JSONResponse(
        content={
            "signal": "Answer Success",
            "answer": answer,
            "full_prompt": full_prompt,
            "chat_history": chat_history
        }
    )    