from .BaseDataModel import BaseDataModel
from .db_schemes import DataChunk
from .enums import DataBaseEnum
from bson import ObjectId
from pymongo import InsertOne

class ChunkModel(BaseDataModel):
    def __init__(self, db_client: object):
        super().__init__(db_client=db_client)
        self.db_collection = self.db_client[DataBaseEnum.COLLECTION_CHUNK_NAME.value]

    @classmethod
    async def create_instance(cls, db_client: object):
        instance = cls(db_client=db_client)
        await instance.init_collection_indexes()
        return instance

    async def init_collection_indexes(self):

        all_collections = await self.db_client.list_collection_names()
        if DataBaseEnum.COLLECTION_CHUNK_NAME.value not in all_collections:
            self.db_collection = self.db_client[DataBaseEnum.COLLECTION_CHUNK_NAME.value]

            indexes = DataChunk.get_indexes()
            for index in indexes:
                await self.db_collection.create_index(
                    index["key"], 
                    name=index["name"], 
                    unique=index["unique"]
                )

    # insert data in the database using db_scheme
    async def insert_data_chunk(self, chunk: DataChunk):
        
        result = await self.db_collection.insert_one(chunk.dict(by_alias=True, exclude_unset=True))
        chunk._id = result.inserted_id
        return chunk
    
    # get all data chunks for a specific project_id / convert chunk_id str to objectId for mongodb
    async def get_data_chunks(self, chunk_id: str):
        result = await self.db_collection.find_one({
            "_id": ObjectId(chunk_id)
        })

        if result is None:
            return None
        
        return DataChunk(**result) # convert dict to DataChunk scheme
    
    async def insert_many_data_chunks(self, chunks: list, batch_size: int = 100):
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]

            operations = [
                InsertOne(chunk.dict(by_alias=True, exclude_unset=True))
                for chunk in batch
            ]

            await self.db_collection.bulk_write(operations)
        
        return len(chunks)
    
    async def delete_chunks_by_projectid(self, project_id: ObjectId):
        result = await self.db_collection.delete_many({
            "chunk_project_id": project_id
        })
        return result.deleted_count