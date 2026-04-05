from fastapi import FastAPI
from routers import BaseAPI, data, nlp
from helpers.database import Base
from helpers.config import get_settings
from contextlib import asynccontextmanager

from store.llm.LLMProviderFactory import LLMProviderFactory
from store.vector_db.VectorDBProviderFactory import VectorDBProviderFactory
from store.llm.templates.template_parser import TemplateParser

from sqlalchemy.ext.asyncio import(create_async_engine,
                                    AsyncSession, 
                                    async_sessionmaker)

@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()

    # Startup: Initialize PostgreSQL Database
    app.db_engine = create_async_engine(settings.DATABASE_URL, echo=False)
    app.db_client = async_sessionmaker(
                        app.db_engine, 
                        class_=AsyncSession,
                        expire_on_commit=False
    )
    
    # # Create tables if not exist
    # async with app.db_engine.begin() as conn:
    #     await conn.run_sync(Base.metadata.create_all)

    # Initialize LLM & VectorDB Providers
    llm_provider_factory = LLMProviderFactory(config=settings)
    vectordb_provider_factory = VectorDBProviderFactory(config=settings, db_client= app.db_client)

    # generation client
    app.generation_client = llm_provider_factory.create_provider(provider=settings.GENERATION_BACKEND)
    app.generation_client.set_generation_model(model_id=settings.GENERATION_MODEL_ID)

    # embedding client
    app.embedding_client = llm_provider_factory.create_provider(provider=settings.EMBEDDING_BACKEND)
    app.embedding_client.set_embedding_model(
        model_id=settings.EMBEDDING_MODEL_ID,
        embedding_size=settings.EMBEDDING_MODEL_SIZE,
    )

    # vector db client
    app.vectordb_client = vectordb_provider_factory.create_provider(
        provider=settings.VECTOR_DB_BACKEND
    )
    app.vectordb_client.connect()

    # template parser
    app.template_parser = TemplateParser(
        language=settings.PRIMARY_LANG,
        default_language=settings.DEFAULT_LANG
    )

    yield

    # Shutdown: Cleanup
    app.vectordb_client.disconnect()
    await app.db_engine.dispose()


app = FastAPI(lifespan=lifespan)

app.include_router(BaseAPI.base_router)
app.include_router(data.data_router)
app.include_router(nlp.nlp_router)
