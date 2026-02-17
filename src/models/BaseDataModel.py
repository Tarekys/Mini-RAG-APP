from sqlalchemy.ext.asyncio import AsyncSession
from helpers.config import get_settings, Settings
import os

class BaseDataModel:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session
        self.app_settings: Settings = get_settings()
