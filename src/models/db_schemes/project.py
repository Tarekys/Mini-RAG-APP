from sqlalchemy.orm import Mapped, mapped_column, validates
from typing import Optional
from helpers.database import Base

class Project(Base):
    __tablename__ = "project"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    project_id: Mapped[str] = mapped_column(unique=True, index=True)

    @validates("project_id")
    def validate_project_id(self, key, value):
        if not value or len(value) < 1:
            raise ValueError("project_id must have at least 1 character")
        if not value.replace("_", "").replace("-", "").isalnum():
            raise ValueError("project_id must be alphanumeric, underscore or dash")
        return value