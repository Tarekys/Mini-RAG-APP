from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, DateTime
from typing import Optional
from datetime import datetime
from helpers.database import Base

class DataSource(Base):
    """ الفكرة هي جلب معلومات عن الملف او اللينك مصدر البيانات المرتبط بمشروع معين """
    __tablename__ = "datasource"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    source_project_id: Mapped[int] = mapped_column(ForeignKey("project.id"))
    source_type: Mapped[str]
    source_name: Mapped[str]
    source_size: Mapped[Optional[int]]
    source_pushed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)