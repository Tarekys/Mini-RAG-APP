from .BaseDataModel import BaseDataModel
from .db_schemes.data_source import DataSource
from sqlalchemy import select

class DataSourceModel(BaseDataModel):

    def __init__(self, db_session: object):
        super().__init__(db_session=db_session)

    async def insert_data_source(self, data_source: DataSource):

        self.db_session.add(data_source)
        await self.db_session.commit()
        await self.db_session.refresh(data_source)
        return data_source

    async def get_all_project_sources(self, source_project_id: int, source_type: str):

        statement = select(DataSource).where(
            DataSource.source_project_id == source_project_id,
            DataSource.source_type == source_type
        )
        result = await self.db_session.execute(statement)
        return result.scalars().all()

    async def get_sources_record(self, source_project_id: int, source_name: str):

        statement = select(DataSource).where(
            DataSource.source_project_id == source_project_id,
            DataSource.source_name == source_name
        )
        result = await self.db_session.execute(statement)
        return result.scalar_one_or_none()

    ## extra function for process_data_endpoint
    async def get_source_by_id(self, source_id: int):
        
        statement = select(DataSource).where(DataSource.id == source_id)
        result = await self.db_session.execute(statement)
        return result.scalar_one_or_none()


    async def get_project_sources(self, source_project_id: int):
        """Get all data sources for a specific project"""
        statement = select(DataSource).where(
            DataSource.source_project_id == source_project_id
        )
        result = await self.db_session.execute(statement)
        return result.scalars().all()