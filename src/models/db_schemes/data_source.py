from pydantic import BaseModel, Field, field_validator
from typing import Optional
from bson.objectid import ObjectId
from datetime import datetime

class DataSource(BaseModel):
    """ الفكرة هي جلب معلومات عن الملف او اللينك مصدر البيانات المرتبط بمشروع معين """

    id: Optional[ObjectId] = Field(None, alias="_id")
    source_project_id: ObjectId
    source_type: str = Field(..., min_length=1)
    source_name: str = Field(..., min_length=1)
    source_size: Optional[int] = Field(gt=0, default=None)
    source_pushed_at: datetime = Field(default= datetime.utcnow)

    class Config:
        arbitrary_types_allowed = True

    @classmethod
    def get_indexes(cls):

        return [
            {
                "key": [ ("source_project_id", 1) ],
                "name": "source_project_id_index_1",
                "unique": False
            },
            {
                "key": [
                    ("source_project_id", 1),
                    ("source_name", 1)
                ],
                "name": "source_project_id_and_name_index_1",
                "unique": True
            }
        ]