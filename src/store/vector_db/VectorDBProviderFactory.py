from .providers import QdrantProvider #class
from .VectorDBEnums import VectorDBEnums
from controllers.BaseController import BaseController #class

class VectorDBProviderFactory:
     def __init__(self, config: dict):
          self.config = config
          self.base_controller = BaseController() #object

     def create_provider(self, provider: str):
          if provider == VectorDBEnums.QDRANT.value:
               db_path = self.base_controller.get_database_path(db_name = self.config.VECTOR_DB_PATH) # First, create the database path

               return QdrantProvider(
                    db_path = db_path,
                    distance_metric = self.config.VECTOR_DB_DISTANCE_METRIC,
               )

          return None