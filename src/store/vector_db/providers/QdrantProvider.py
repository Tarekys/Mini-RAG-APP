from qdrant_client import models, QdrantClient
from ..VectorDBInterface import VectorDBInterface
from ..VectorDBEnums import DistanceMetricsEnums
from typing import List
import logging
from models.db_schemes import RetrievalDocument


class QdrantProvider(VectorDBInterface):
     def __init__(self, db_client: str, default_vector_size: int =768, distance_metric: str = None):

          self.client = None
          self.db_client = db_client
          self.default_vector_size = default_vector_size
          self.distance_metric = None

          if distance_metric == DistanceMetricsEnums.COSINE.value:
               self.distance_metric = models.Distance.COSINE
          elif distance_metric == DistanceMetricsEnums.DOT.value:
               self.distance_metric = models.Distance.DOT
          elif distance_metric == DistanceMetricsEnums.EUCLID.value:
               self.distance_metric = models.Distance.EUCLID
          else:
               raise ValueError(f"Unsupported distance metric: {distance_metric}")

          self.logger = logging.getLogger("uvicorn")

     async def connect(self):
          self.client = QdrantClient(path=self.db_client)

     async def disconnect(self):
          self.client = None

     async def is_collection_existed(self, collection_name: str) -> bool:
          return self.client.collection_exists(collection_name = collection_name)

     async def create_collection(self, collection_name: str,
                                   embedding_size: int,
                                   do_reset: bool = False
                                ):
          if do_reset:
               await self.delete_collection(collection_name)

          if not await self.is_collection_existed(collection_name):
               self.logger.info(f"Creating collection: {collection_name}...")
               self.client.create_collection(
                    collection_name = collection_name,
                    vectors_config = models.VectorParams(
                         size = embedding_size,
                         distance = self.distance_metric
                         )
               )
               self.logger.info(f"Collection created: {collection_name}")
               return True

          return False

     async def list_all_collections(self) -> List:
          return self.client.get_collections()

     async def get_collection_info(self, collection_name: str) -> dict:
          return self.client.get_collection(collection_name = collection_name)
     
     async def delete_collection(self, collection_name: str):
          if await self.is_collection_existed(collection_name):
               self.logger.info(f"Deleting collection: {collection_name}")
               return self.client.delete_collection(collection_name = collection_name)

     async def insert_one(self, collection_name: str,
                          text: str,
                          vector: list,
                          metadata: list = None,
                          record_id: str = None
                          ):
          if not self.is_collection_existed(collection_name):
               self.logger.error(f"can't insert into {collection_name} collection because it does not exist")
               return False
          try:
               _ = self.client.upload_points(
                    collection_name = collection_name,
                    points = [
                         models.PointStruct(id = record_id,
                                            vector = vector,
                                            payload ={"text": text, "metadata": metadata}
                         )
                    ]
               )
          except Exception as e:
               self.logger.error(f"Error when uploading one: {e}")
               return False

          return True
          
     async def insert_many(self, collection_name: str,
                         texts: list,
                         vectors: list,
                         metadata: list = None,
                         record_id: list = None,
                         batch_size: int = 50
                         ):
          if metadata is None:
               metadata = [None] * len(texts)
          
          if record_id is None:
               record_id = list(range(0, len(texts)))
          
          for i in range(0, len(texts), batch_size):
               batch_end = i + batch_size
               
               batch_texts = texts[i:batch_end]
               batch_vectors = vectors[i:batch_end]
               batch_metadata = metadata[i:batch_end]
               batch_record_id = record_id[i:batch_end]

               batch_points = [

                    models.PointStruct(
                         id = batch_record_id[x],
                         vector = batch_vectors[x],
                         payload = {"text": batch_texts[x], "metadata": batch_metadata[x]}
                    )
                    
                    for x in range(len(batch_texts))
               ]

               try:
                    _ = self.client.upload_points(
                         collection_name = collection_name,
                         points = batch_points
                    )
               except Exception as e:
                    self.logger.error(f"Error when uploading batch: {e}")
                    return False
          
          return True


     async def search_vector(self, collection_name: str, vector: list, limit: int = 5):

          results = self.client.query_points(
               collection_name = collection_name,
               query = vector,
               limit = limit,
               search_params=models.SearchParams(
                    hnsw_ef=128,
                    exact=False
               )
          )
          if not results or not results.points: # results.points is list الطريقة الحديثة من qdrant
               return None

          return [
               RetrievalDocument(**{
                    "text": result.payload.get("text", ""),
                    "score": result.score,
               })
               for result in results.points
          ]