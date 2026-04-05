from ..VectorDBInterface import VectorDBInterface
from ..VectorDBEnums import PGVectorMetricsEnums, PGVectorTableSchemaEnums, PGVectorIndexTypeEnums
from typing import List
import json
import logging
from models.db_schemes import RetrievalDocument
from sqlalchemy.sql import text as sql_text
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import bindparam

class PGVectorProvider(VectorDBInterface):
     def __init__(self, db_client, default_vector_size: int =768, distance_metric: str = None, index_threshold: int = 1000):
          self.db_client = db_client
          self.default_vector_size = default_vector_size
          self.distance_metric = distance_metric
          self.index_threshold = index_threshold

          self.table_prefix = PGVectorTableSchemaEnums._PREFIX.value

          self.logger = logging.getLogger("uvicorn")

          self.default_index_name = lambda collection_name: f"{collection_name}_vector_idx"
 
     async def connect(self):
          async with self.db_client() as session:
               await session.execute(sql_text(
                    """
                    CREATE EXTENSION IF NOT EXISTS vector;
                    """
               ))
               self.logger.info("Connected to PostgreSQL")
               await session.commit()

     async def disconnect(self):
          pass


     async def is_collection_existed(self, collection_name: str) -> bool:
          """
          WHERE schemaname = 'public': احتفظ به - لا يضر، ويمنع مشاكل إذا أضفت schemas لاحقاً.
          """
          async with self.db_client() as session:
               list_tables = await session.execute(
                    sql_text(
                    """
                    SELECT 1 FROM pg_tables
                    WHERE tablename = :collection_name
                    LIMIT 1
                    """
               ), {"collection_name": collection_name})
               
               return list_tables.scalar_one_or_none() is not None


     async def list_all_collections(self) -> List: # collucation == table

          records = []
          async with self.db_client() as session:
               list_tables = sql_text(
                    """
                    SELECT tablename FROM pg_tables
                    WHERE tablename LIKE :table_prefix
                    """
               )
               result = await session.execute(list_tables, {"table_prefix": self.table_prefix})
               records = result.scalars().all()
          return records


     async def get_collection_info(self, collection_name: str) -> dict:
          async with self.db_client() as session:

               table_info_sql = sql_text(
                    """
                    SELECT schemaname, tablename, tableowner, tablespace, hasindexes 
                    FROM pg_tables 
                    WHERE tablename = :collection_name
                    """
               )
               record_count_sql = sql_text(f'SELECT COUNT(*) FROM {collection_name}')

               table_info_result = await session.execute(table_info_sql, {"collection_name": collection_name})
               record_count_result = await session.execute(record_count_sql)
               
               table_info = table_info_result.fetchone()
               if not table_info:
                    return None
               
               record_count = record_count_result.scalar_one()
               
               return {
                    "table_info": {
                        "schemaname": table_info[0],
                        "tablename":  table_info[1],
                        "tableowner": table_info[2],
                        "tablespace": table_info[3],
                        "hasindexes": table_info[4],
                    },
                    "record_count": record_count,
                }   

     async def delete_collection(self, collection_name: str):
          async with self.db_client() as session:

               self.logger.info(f"Deleting collection: {collection_name}")

               await session.execute(sql_text(f'DROP TABLE IF EXISTS {collection_name}'))
               await session.commit()

     async def create_collection(self,
                           collection_name: str,
                           embedding_size: int,
                           do_reset: bool = False):
          if do_reset:
               _ = await self.delete_collection(collection_name)

          is_collection_existed = await self.is_collection_existed(collection_name)
          if not is_collection_existed:
               self.logger.info(f"Creating collection: {collection_name}...")

               async with self.db_client() as session:
                    create_sql = sql_text(
                         f'CREATE TABLE {collection_name} ('
                              f'{PGVectorTableSchemaEnums.ID.value} bigserial PRIMARY KEY,'
                              f'{PGVectorTableSchemaEnums.TEXT.value} text, '
                              f'{PGVectorTableSchemaEnums.VECTOR.value} vector({embedding_size}), '
                              f'{PGVectorTableSchemaEnums.METADATA.value} jsonb DEFAULT \'{{}}\', '
                              f'{PGVectorTableSchemaEnums.CHUNK_ID.value} integer, '
                              f'FOREIGN KEY ({PGVectorTableSchemaEnums.CHUNK_ID.value}) REFERENCES datachunk(chunk_id)'
                         ') '
                         )
                    await session.execute(create_sql)
                    await session.commit()
               
               self.logger.info(f"Collection created: {collection_name}")
               return True
          return False

     async def is_index_existed(self, collection_name: str) -> bool:
        index_name = self.default_index_name(collection_name)
        async with self.db_client() as session:
          check_sql = sql_text(f""" 
                              SELECT 1 
                              FROM pg_indexes 
                              WHERE tablename = :collection_name
                              AND indexname = :index_name
                              """)
          results = await session.execute(check_sql, {"index_name": index_name, "collection_name": collection_name})
          return bool(results.scalar_one_or_none())


     async def create_vector_index(self, collection_name: str,
                                        index_type: str = PGVectorIndexTypeEnums.HNSW.value):
        is_index_existed = await self.is_index_existed(collection_name=collection_name)

        if is_index_existed:
            return False
        
        async with self.db_client() as session:

          count_sql = sql_text(f'SELECT COUNT(*) FROM {collection_name}')
          result = await session.execute(count_sql)
          records_count = result.scalar_one()

          if records_count < self.index_threshold:
               return False
          
          self.logger.info(f"START: Creating vector index for collection: {collection_name}")
          
          index_name = self.default_index_name(collection_name)
          create_idx_sql = sql_text(
                                   f'CREATE INDEX {index_name} ON {collection_name} '
                                   f'USING {index_type} ({PGVectorTableSchemaEnums.VECTOR.value} {self.distance_metric})'
                                   )
          await session.execute(create_idx_sql)
          await session.commit()
          self.logger.info(f"END: Created vector index for collection: {collection_name}")
          return True


     async def reset_vector_index(self, collection_name: str, 
                                       index_type: str = PGVectorIndexTypeEnums.HNSW.value) -> bool:

        index_name = self.default_index_name(collection_name)
        async with self.db_client() as session:
            drop_sql = sql_text(f'DROP INDEX IF EXISTS {index_name}')
            await session.execute(drop_sql)
            await session.commit()

        return await self.create_vector_index(collection_name=collection_name, index_type=index_type)


     async def insert_one(self, collection_name: str,
                          text: str,
                          vector: list,
                          metadata: list = None,
                          record_id: str = None):
                          
          is_collection_existed = await self.is_collection_existed(collection_name)
          if not is_collection_existed:
               self.logger.info(f"Collection {collection_name} does not exist. Cannot insert record.")
               return False
          
          if not record_id:
               self.logger.error("Can not insert record without chunk ID.")
               return False

          async with self.db_client() as session:
               insert_sql = sql_text(
                    f'INSERT INTO {collection_name} ({PGVectorTableSchemaEnums.TEXT.value}, {PGVectorTableSchemaEnums.VECTOR.value}, {PGVectorTableSchemaEnums.METADATA.value}, {PGVectorTableSchemaEnums.CHUNK_ID.value}) '
                    'VALUES (:text, :vector, :metadata, :chunk_id)'
               ).bindparams(
                    bindparam('vector', type_=Vector(self.default_vector_size)),
                    bindparam('metadata', type_=JSONB)
               )

               await session.execute(insert_sql, {
                    "text": text,
                    'vector': vector,
                    "metadata": metadata if metadata is not None else {},
                    "chunk_id": record_id
               })
               await session.commit()
          return True


     async def insert_many(self, collection_name: str,
                          texts: list,
                          vectors: list,
                          metadata: list = None,
                          record_id: list = None,
                          batch_size: int = 50):

          is_collection_existed = await self.is_collection_existed(collection_name)
          if not is_collection_existed:
               self.logger.info(f"Collection {collection_name} does not exist. Cannot insert record.")
               return False
          
          if len(texts) != len(vectors):
               self.logger.error("Texts and vectors must have the same length.")
               return False

          if not metadata or len(metadata) == 0:
               metadata = [None] * len(texts) # حتى لو فارغة فــ هيكون لها حجم 
               
          if record_id is None or len(record_id) == 0:
               record_id = list(range(len(texts)))

          async with self.db_client() as session:
               for i in range(0, len(texts), batch_size):
                    batch_texts = texts[i:i+batch_size]
                    batch_vectors = vectors[i:i + batch_size]
                    batch_metadata = metadata[i:i + batch_size]
                    batch_record_ids = record_id[i:i + batch_size]

                    values = []

                    for _text, _vector, _metadata, _record_id in zip(batch_texts, batch_vectors, batch_metadata, batch_record_ids):
                        
                        values.append({
                            'text': _text,
                            'vector': _vector,
                            'metadata': _metadata if _metadata is not None else {},
                            'chunk_id': _record_id
                        })
                    
                    batch_insert_sql = sql_text(f'INSERT INTO {collection_name} '
                                    f'({PGVectorTableSchemaEnums.TEXT.value}, '
                                    f'{PGVectorTableSchemaEnums.VECTOR.value}, '
                                    f'{PGVectorTableSchemaEnums.METADATA.value}, '
                                    f'{PGVectorTableSchemaEnums.CHUNK_ID.value}) '
                                    f'VALUES (:text, :vector, :metadata, :chunk_id)'
                                    ).bindparams(
                                        bindparam('vector', type_=Vector(self.default_vector_size)),
                                        bindparam('metadata', type_=JSONB)
                                    )
                    
                    try:
                         await session.execute(batch_insert_sql, values)
                    except Exception as e:
                         self.logger.error(f"PGVector Insert Batch Error: {e}")
                         if hasattr(e, 'orig'):
                              self.logger.error(f"Original DBAPI error: {e.orig}")
                         raise

               await session.commit()
               self.logger.info(f"[insert_many] Committed all batches to {collection_name}")

          await self.create_vector_index(collection_name = collection_name)
          return True

     async def search_vector(self, collection_name: str, vector: list, limit: int) -> List[RetrievalDocument]:

          is_collection_existed = await self.is_collection_existed(collection_name)
          if not is_collection_existed:
               self.logger.warning(f"[search_vector] Collection {collection_name} does not exist.")
               return False

          self.logger.info(f"[search_vector] Searching in {collection_name}, vector_len={len(vector)}, limit={limit}")

          async with self.db_client() as session:
               search_sql = sql_text(
                    f'SELECT {PGVectorTableSchemaEnums.TEXT.value} as text, '
                    f'1 - ({PGVectorTableSchemaEnums.VECTOR.value} <=> :vector) as score'
                    f' FROM {collection_name}'
                    f' ORDER BY score DESC'
                    f' LIMIT {limit}'
               ).bindparams(
                    bindparam('vector', type_=Vector(self.default_vector_size))
               )
               
               try:
                    result = await session.execute(search_sql, {"vector": vector})
                    records = result.fetchall()
                    self.logger.info(f"[search_vector] DB returned {len(records)} records.")
                    return [
                         RetrievalDocument(
                              text=record.text,
                              score=record.score
                         )
                         for record in records
                    ]
               except Exception as e:
                    self.logger.error(f"[search_vector] DB error: {e}")
                    return False

