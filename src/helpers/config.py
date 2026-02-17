from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """
    المتغيرات في التطبيق - هستدعيه بستخدام الكلاس ده في اي مكان
    بدل الطريقة العادية
    """

    APP_NAME: str
    APP_VERSION: str
    GROQ_API_KEY: str
 
    FILE_ALLOWED_TYPES: list
    FILE_MAX_SIZE: int
    FILE_CHUNK_SIZE : int

    DATABASE_URL: str

    class Config:
        env_file = ".env"

def get_settings():
    return Settings()