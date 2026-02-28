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
        """Get all data sources for a specific project with chunk counts"""
        from .db_schemes.data_chunk import DataChunk
        from sqlalchemy import func
        
        statement = (
            select(
                DataSource,
                func.count(DataChunk.id).label("total_chunks")
            )
            .outerjoin(DataChunk, DataSource.id == DataChunk.chunk_file_id)
            .where(DataSource.source_project_id == source_project_id)
            .group_by(DataSource.id)
        )
        result = await self.db_session.execute(statement)
        return result.all()

    async def get_all_sources_with_chunks(self):
        """Get all data sources across all projects with chunk counts"""
        from .db_schemes.data_chunk import DataChunk
        from .db_schemes.project import Project
        from sqlalchemy import func
        
        statement = (
            select(
                DataSource,
                Project.project_id,
                func.count(DataChunk.id).label("total_chunks")
            )
            .join(Project, DataSource.source_project_id == Project.id)
            .outerjoin(DataChunk, DataSource.id == DataChunk.chunk_file_id)
            .group_by(DataSource.id, Project.project_id)
        )
        result = await self.db_session.execute(statement)
        return result.all()