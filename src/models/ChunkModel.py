from .BaseDataModel import BaseDataModel
from .db_schemes.data_chunk import DataChunk
from sqlalchemy import select, delete, func

class ChunkModel(BaseDataModel):
    def __init__(self, db_session: object):
        super().__init__(db_session=db_session)

    # insert data
    async def insert_data_chunk(self, chunk: DataChunk):
        async with self.db_session as session:
            session.add(chunk)
            await session.commit()
            await session.refresh(chunk)
        return chunk
    
    # get data chunk by id
    async def get_data_chunk(self, chunk_id: int):
        async with self.db_session as session:
            statement = select(DataChunk).where(DataChunk.chunk_id == chunk_id)
            result = await session.execute(statement)
            return result.scalar_one_or_none()
    
    # insert many data chunks
    async def insert_many_data_chunks(self, chunks: list, batch_size: int = 100):
        async with self.db_session as session:
            for i in range(0, len(chunks), batch_size):
                batch = chunks[i:i + batch_size]
                session.add_all(batch)
                await session.commit()
            
            return len(chunks)
    
    # delete chunks by project id
    async def delete_chunks_by_projectid(self, project_id: int):
        async with self.db_session as session:
            statement = delete(DataChunk).where(DataChunk.chunk_project_id == project_id)
            result = await session.execute(statement)
            await session.commit()
            return result.rowcount

    # get chunks by project id
    async def get_chunks_by_project_id(self, project_id: int, page_no: int=1, page_size: int=50):
        async with self.db_session as session:
            offset = (page_no - 1) * page_size
            statement = select(DataChunk).where(DataChunk.chunk_project_id == project_id).offset(offset).limit(page_size)
            result = await session.execute(statement)
            return result.scalars().all()
    

    async def get_total_chunks_count(self, project_id: int):
        total_count = 0
        async with self.db_session as session:
            statement = select(func.count(DataChunk.chunk_id)).where(DataChunk.chunk_project_id == project_id)
            records_count = await session.execute(statement)
            total_count = records_count.scalar()
        
        return total_count