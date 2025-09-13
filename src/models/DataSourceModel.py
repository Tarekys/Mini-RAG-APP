from .BaseDataModel import BaseDataModel
from .db_schemes import DataSource
from .enums import DataBaseEnum
from bson import ObjectId

class DataSourceModel(BaseDataModel):

    def __init__(self, db_client: object):
        super().__init__(db_client=db_client)
        self.db_collection = self.db_client[DataBaseEnum.COLLECTION_DATA_SOURCE_NAME.value]

    @classmethod
    async def create_instance(cls, db_client: object):

        instance = cls(db_client=db_client)
        await instance.init_collection_indexes()
        return instance


    async def init_collection_indexes(self):
        all_collections = await self.db_client.list_collection_names()
        # if collection not exists create it
        if DataBaseEnum.COLLECTION_DATA_SOURCE_NAME.value not in all_collections:
            self.db_collection = self.db_client[DataBaseEnum.COLLECTION_DATA_SOURCE_NAME.value]

            indexes = DataSource.get_indexes()
            for index in indexes:
                await self.db_collection.create_index(
                    index["key"], 
                    name=index["name"], 
                    unique=index["unique"]
                )
    # هنعمل داله نجيب بيها معلومات عن مصدر البيانات المرتبط بمشروع معين
    async def insert_data_source(self, data_source: DataSource):
        
        result = await self.db_collection.insert_one(data_source.dict(by_alias=True, exclude_unset=True))
        data_source.id = result.inserted_id
        return data_source

    async def get_all_project_sources(self, source_project_id: str, source_type: str):

        records = await self.db_collection.find(
            {"source_project_id": ObjectId(source_project_id),
             "source_type": source_type}
            ).to_list(length=None)

        return [
            DataSource(**record)
            for record in records
        ]

    async def get_sources_record(self, source_project_id: str, source_name: str):
        record = await self.db_collection.find_one(
            {"source_project_id": ObjectId(source_project_id),
             "source_name": source_name}
            )

        if record:
            return DataSource(**record)
        
        return None

    ## extra function for process_data_endpoint
    async def get_source_by_id(self, source_id: str):
        return await self.db_collection.find_one(
            {"_id": ObjectId(source_id)}
        )