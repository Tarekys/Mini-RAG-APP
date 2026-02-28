from .BaseDataModel import BaseDataModel
from .db_schemes.data_chunk import DataChunk
from sqlalchemy import select, delete

class ChunkModel(BaseDataModel):
    def __init__(self, db_session: object):
        super().__init__(db_session=db_session)

    # insert data in the database using db_scheme
    async def insert_data_chunk(self, chunk: DataChunk):
        self.db_session.add(chunk)
        await self.db_session.commit()
        await self.db_session.refresh(chunk)
        return chunk
    
    # get all data chunks for a specific project_id
    async def get_data_chunks(self, chunk_id: int):

        statement = select(DataChunk).where(DataChunk.id == chunk_id)
        result = await self.db_session.execute(statement)
        return result.scalar_one_or_none()
    
    async def insert_many_data_chunks(self, chunks: list, batch_size: int = 100):
        # SQLAlchemy handles batch inserts efficiently with add_all
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            self.db_session.add_all(batch)
            await self.db_session.commit()
        
        return len(chunks)
    
    async def delete_chunks_by_projectid(self, project_id: int):

        statement = delete(DataChunk).where(DataChunk.chunk_project_id == project_id)
        result = await self.db_session.execute(statement)
        await self.db_session.commit()
        return result.rowcount

    async def get_chunks_by_project_id(self, project_id: int, page_no: int=1, page_size: int=50):

        offset = (page_no - 1) * page_size
        statement = select(DataChunk).where(DataChunk.chunk_project_id == project_id).offset(offset).limit(page_size)

        result = await self.db_session.execute(statement)
        return result.scalars().all()
