"""
أنشأنا الملف ده عشان لو فيه حاجات مشتركة كتيرة في DataController
   في دوال مختلفة 
   يبقا اكتبها مره واحده هنا و استدعيها دائما
"""

from helpers import config
import os
import random
import string
import logging

class BaseController:
    def __init__(self):

        self.app_settings = config.get_settings()
        self.logger = logging.getLogger(self.__class__.__name__)

        self.base_dir =  os.path.dirname(os.path.dirname(__file__)) # المسار الحالي -> هات مسار الاب منه
        self.files_dir = os.path.join(
            self.base_dir, "assetss/files"
        )

        self.database_dir = os.path.join( # create folder for database
            self.base_dir, "assetss/database"
        )

    def generate_random_name(self, length: int=7):
        return "".join(random.choices(string.ascii_lowercase + string.digits, k= length))
    
    def get_database_path(self, db_name: str):
         """
         this function will return the path of the database
         and if the database does not exist it will create it
         """
         database_path = os.path.join(self.database_dir, db_name)

         if not os.path.exists(database_path):
              os.makedirs(database_path)
         
         return database_path