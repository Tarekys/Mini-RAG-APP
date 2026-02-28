from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, JSON
from typing import Dict
from helpers.database import Base
from pydantic import BaseModel

class DataChunk(Base):
    __tablename__ = "datachunk"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    chunk_text: Mapped[str]
    chunk_metadata: Mapped[Dict] = mapped_column(JSON, default=dict)
    chunk_order: Mapped[int]
    
    chunk_project_id: Mapped[int] = mapped_column(ForeignKey("project.id"))
    chunk_file_id: Mapped[int] = mapped_column(ForeignKey("datasource.id"))


class RetrievalDocument(BaseModel):
    text: str
    score: float
    