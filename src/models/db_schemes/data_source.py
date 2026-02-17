from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from datetime import datetime
from helpers.database import Base

class DataSource(Base):
    """ الفكرة هي جلب معلومات عن الملف او اللينك مصدر البيانات المرتبط بمشروع معين """
    __tablename__ = "datasource"
    
    id = Column(Integer, primary_key=True, index=True)
    source_project_id = Column(Integer, ForeignKey("project.id"), nullable=False)
    source_type = Column(String, nullable=False)
    source_name = Column(String, nullable=False)
    source_size = Column(Integer, nullable=True)
    source_pushed_at = Column(DateTime, default=datetime.utcnow)