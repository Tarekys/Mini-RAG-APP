from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import validates
from helpers.database import Base

class Project(Base):
    __tablename__ = "project"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(String, unique=True, index=True, nullable=False)

    @validates("project_id")
    def validate_project_id(self, key, value):
        if not value or len(value) < 1:
            raise ValueError("project_id must have at least 1 character")
        if not value.replace("_", "").replace("-", "").isalnum():
            raise ValueError("project_id must be alphanumeric, underscore or dash")
        return value