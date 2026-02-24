from pydantic_settings import BaseSettings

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

    # Qdrant
    VECTOR_DB_BACKEND: str
    VECTOR_DB_PATH: str
    VECTOR_DB_DISTANCE_METRIC: str
    
    class Config:
        env_file = ".env"

def get_settings():
    return Settings()