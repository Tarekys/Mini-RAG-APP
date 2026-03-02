from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import UUID, ForeignKey, Index, DateTime, func
from datetime import datetime

from sqlalchemy.dialects.postgresql import JSONB
from helpers.database import Base
import uuid

class DataSource(Base):
    """ الفكرة هي جلب معلومات عن الملف او اللينك مصدر البيانات المرتبط بمشروع معين """
    __tablename__ = "datasource"
    
    source_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    source_uuid: Mapped[UUID] = mapped_column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False)

    source_type: Mapped[str] = mapped_column(nullable=False)
    source_name: Mapped[str] = mapped_column(nullable=False)
    source_size: Mapped[int] = mapped_column(nullable=True)
    source_config: Mapped[dict] = mapped_column(JSONB, nullable=True)

    source_project_id: Mapped[int] = mapped_column(ForeignKey("projects.project_id"), nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=True)

    # Relationship
    project: Mapped["Project"] = relationship(back_populates="datasource")
    datachunk: Mapped[list["DataChunk"]] = relationship(back_populates="datasource")
    
    __table_args__ = (
        Index("ix_datasource_project_id", "source_project_id"),
        Index("ix_datasource_type", "source_type"),
    )
