"""
أنشأنا الملف ده عشان لو فيه حاجات مشتركة كتيرة في DataController
   في دوال مختلفة 
   يبقا اكتبها مره واحده هنا و استدعيها دائما
"""

from helpers import config
import os
import random
import string

class BaseController:
    def __init__(self):

        self.app_settings = config.get_settings()

        self.base_dir =  os.path.dirname(os.path.dirname(__file__)) # المسار الحالي -> هات مسار الاب منه
        self.files_dir = os.path.join(
            self.base_dir, "assetss/files"
        )

    def generate_random_name(self, length: int=7):
        return "".join(random.choices(string.ascii_lowercase + string.digits, k= length))
    