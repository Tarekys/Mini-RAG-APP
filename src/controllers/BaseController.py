"""
أنشأنا الملف ده عشان لو فيه حاجات مشتركة كتيرة في DataController
   في دوال مختلفة 
   يبقا اكتبها مره واحده هنا و استدعيها دائما
"""

from helpers import config

class BaseController:
    def __init__(self):
        self.app_settings = config.get_settings()

