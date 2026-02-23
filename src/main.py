from fastapi import FastAPI
from routers import BaseAPI, data
from helpers.database import init_db
from helpers.config import get_settings
from contextlib import asynccontextmanager
from store.llm.LLMProviderFactory import LLMProviderFactory

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize database
    await init_db()

    settings = get_settings()

    # Initialize LLM Provider
    llm_provider_factory = LLMProviderFactory(config = settings)

    # generation client
    app.generation_client = llm_provider_factory.create_provider(provider = settings.GENERATION_BACKEND)
    app.generation_client.set_generation_model(model_id = settings.GENERATION_MODEL_ID)

    # embedding client
    app.embedding_client = llm_provider_factory.create_provider(provider = settings.EMBEDDING_BACKEND)
    app.embedding_client.set_embedding_model(
                model_id = settings.EMBEDDING_MODEL_ID,
                embedding_size = settings.EMBEDDING_MODEL_SIZE,
                )
    
    yield
    # Shutdown: cleanup if needed
    pass

app = FastAPI(lifespan=lifespan)

app.include_router(BaseAPI.base_router)
app.include_router(data.data_router)
