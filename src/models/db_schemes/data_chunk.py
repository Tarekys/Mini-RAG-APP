from pydantic import BaseModel, Field, validator
from typing import Optional
from bson.objectid import ObjectId

class DataChunk(BaseModel):

    id: Optional[ObjectId] = Field(default=None, alias="_id") # عشان _id يعتبر ادي برايفت / alias اسم مستعار
    chunk_text: str = Field(..., min_length=1)
    chunk_metadata: dict
    chunk_order: int = Field(..., gt=0)
    chunk_project_id: ObjectId # يربط بين رقم الملف project_id to data extracted from this file .pdf or .txt
    chunk_file_id: ObjectId # يربط بين رقم الملف file_id to data extracted from this file .pdf or .txt

    class Config:
        arbitrary_types_allowed = True

    # add static method to get indexing of chunk_project_id
    @classmethod
    def get_indexes(cls):

        return [{
            "key": [ ("chunk_project_id", 1) ],
            "name": "chunk_project_id_index_1",
            "unique": False
        }] # return list of indexes