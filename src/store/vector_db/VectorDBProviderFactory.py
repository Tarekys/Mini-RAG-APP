from .providers.QdrantProvider import QdrantProvider
from .providers.PGVectorProvider import PGVectorProvider
from .VectorDBEnums import VectorDBEnums, PGVectorMetricsEnums
from controllers.BaseController import BaseController #class
from sqlalchemy.orm import sessionmaker

class VectorDBProviderFactory:
     def __init__(self, config: dict, db_client: sessionmaker= None):
          self.config = config
          self.base_controller = BaseController() #object
          self.db_client = db_client

     def create_provider(self, provider: str):
          if provider == VectorDBEnums.QDRANT.value:
               qdrant_db_client = self.base_controller.get_database_path(db_name = self.config.VECTOR_DB_PATH) # First, create the database path
               return QdrantProvider(
                    db_client = qdrant_db_client,
                    default_vector_size=self.config.EMBEDDING_MODEL_SIZE,
                    distance_metric = self.config.VECTOR_DB_DISTANCE_METRIC,
               )


          if provider == VectorDBEnums.PGVECTOR.value:
               # Map generic metric name to pgvector operator class
               pg_metric_map = {
                    "COSINE": PGVectorMetricsEnums.COSINE.value,   # vector_cosine_ops
                    "DOT":    PGVectorMetricsEnums.DOT.value,       # vector_l2_ops
               }
               pg_distance_metric = pg_metric_map.get(
                    self.config.VECTOR_DB_DISTANCE_METRIC,
                    PGVectorMetricsEnums.COSINE.value  # default
               )
               return PGVectorProvider(
                    db_client=self.db_client,
                    distance_metric=pg_distance_metric,
                    default_vector_size=self.config.EMBEDDING_MODEL_SIZE,
                    index_threshold=self.config.VECTOR_DB_PGVEC_INDEX_THRESHOLD,
               )
          
          return None