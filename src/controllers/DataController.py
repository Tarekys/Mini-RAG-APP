from .BaseController import BaseController 
from fastapi import  Depends, UploadFile


class DataController(BaseController):

    def __init__(self):
        super().__init__()
        self.size_scale = 1048576  # 1 MB in bytes

    def validate_uploaded_data(self, file: UploadFile):
        if file.content_type not in self.app_settings.FILE_ALLOWED_TYPES:
            return False, {"Error": "File type not allowed"}
        
        if file.size > self.app_settings.FILE_MAX_SIZE * self.size_scale:
            return False, {"error": "File size exceeds the maximum limit"}

        return True, {"message": "File uploaded successfully"}    