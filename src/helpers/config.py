from pydantic_settings import BaseSettings
from dotenv import load_dotenv
from typing import List
import os

# Load .env file and override system environment variables
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(env_path, override=True)

class Settings(BaseSettings):
    """
    المتغيرات في التطبيق - هستدعيه بستخدام الكلاس ده في اي مكان
    بدل الطريقة العادية
    """

    APP_NAME: str
    APP_VERSION: str
 
    FILE_ALLOWED_TYPES: list
    FILE_MAX_SIZE: int
    FILE_CHUNK_SIZE : int

    DATABASE_URL: str

    GENERATION_BACKEND: str
    EMBEDDING_BACKEND: str

    # APIs Keys
    OPENAI_API_KEY: str = None
    OPENAI_BASE_URL: str = None
    COHERE_API_KEY: str = None

    # Models
    GENERATION_MODEL_ID: str = None
    EMBEDDING_MODEL_ID: str = None
    EMBEDDING_MODEL_SIZE: int = None

    # Default Parameters for LLMs
    DEFAULT_INPUT_MAX_CHAR: int = None
    DEFAULT_OUTPUT_MAX_TOKENS: int = None
    DEFAULT_TEMPERATURE:float = None

    # Vector DB
    LIST_OF_VECTOR_DB_BACKEND: List[str] = None
    VECTOR_DB_BACKEND: str
    VECTOR_DB_PATH: str
    VECTOR_DB_DISTANCE_METRIC: str
    VECTOR_DB_PGVEC_INDEX_THRESHOLD: int = 100

    # Default Language
    DEFAULT_LANG: str = "en"
    PRIMARY_LANG: str = "en"
    
    class Config:
        env_file = ".env"

def get_settings():
    return Settings()