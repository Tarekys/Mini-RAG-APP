from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import UUID, DateTime, func
import uuid
from helpers.database import Base
from datetime import datetime

class Project(Base):
    __tablename__ = "projects"
    
    project_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    project_uuid: Mapped[UUID] = mapped_column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=True)

    # Relationship
    datasource: Mapped[list["DataSource"]] = relationship(back_populates="project")
    datachunk: Mapped[list["DataChunk"]] = relationship(back_populates="project")