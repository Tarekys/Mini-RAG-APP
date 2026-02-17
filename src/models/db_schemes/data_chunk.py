from sqlalchemy import Column, Integer, String, ForeignKey, JSON
from helpers.database import Base

class DataChunk(Base):
    __tablename__ = "datachunk"

    id = Column(Integer, primary_key=True, index=True)
    chunk_text = Column(String, nullable=False)
    chunk_metadata = Column(JSON, default=dict)
    chunk_order = Column(Integer, nullable=False)
    chunk_project_id = Column(Integer, ForeignKey("project.id"), nullable=False)
    chunk_file_id = Column(Integer, ForeignKey("datasource.id"), nullable=False)