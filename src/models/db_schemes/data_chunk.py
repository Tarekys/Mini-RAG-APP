from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, JSON, Index
from sqlalchemy import UUID
from typing import Dict
from helpers.database import Base
from pydantic import BaseModel
import uuid

class DataChunk(Base):
    __tablename__ = "datachunk"

    chunk_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    chunk_uuid: Mapped[UUID] = mapped_column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False)

    chunk_text: Mapped[str] = mapped_column(nullable=False)
    chunk_metadata: Mapped[Dict] = mapped_column(JSON, default=dict)
    chunk_order: Mapped[int] = mapped_column(nullable=False)
    
    chunk_project_id: Mapped[int] = mapped_column(ForeignKey("projects.project_id"), nullable=False)
    chunk_source_id: Mapped[int] = mapped_column(ForeignKey("datasource.source_id"), nullable=False)

    # Relationship
    project: Mapped["Project"] = relationship(back_populates="datachunk")
    datasource: Mapped["DataSource"] = relationship(back_populates="datachunk")

    __table_args__ = (
        Index("ix_datachunk_project_id", "chunk_project_id"),
        Index("ix_datachunk_source_id", "chunk_source_id"),
    )

class RetrievalDocument(BaseModel):
    text: str
    score: float
    