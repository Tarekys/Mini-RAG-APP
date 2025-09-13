from .BaseController import BaseController 
from .ProjectController import ProjectController 
from fastapi import  Depends, UploadFile
from models import ResponseMessages # constants for response messages
import re
import os

class DataController(BaseController):

    def __init__(self):
        super().__init__()
        self.size_scale = 1048576  # 1 MB in bytes

    def validate_uploaded_data(self, file: UploadFile):
        if file.content_type not in self.app_settings.FILE_ALLOWED_TYPES:
            return False, ResponseMessages.FILE_TYPE_NOT_ALLOWED.value

        if file.size > self.app_settings.FILE_MAX_SIZE * self.size_scale:
            return False, ResponseMessages.FILE_SIZE_EXCEEDED.value

        return True, ResponseMessages.FILE_UPLOADED_SUCCESSFULLY.value
    
    def generate_unique_filepath(self, original_filename: str, project_id: str):

        random_key = self.generate_random_name()
        project_path = ProjectController().get_project_path(project_id = project_id) 

        cleaned_file_name = self.get_clean_filename(
            original_filename = original_filename,
            )

        new_file_path = os.path.join(
           project_path, random_key + "_" + cleaned_file_name)
        
        # التأكد من أن الملف الجديد اصلا موجود من قبل او لأ
        while os.path.exists(new_file_path):
            random_key = self.generate_random_name()
            new_file_path = os.path.join(
                project_path,
                random_key + "_" + cleaned_file_name)
        
        return new_file_path,  random_key + "_" + cleaned_file_name


    def get_clean_filename(self, original_filename: str):
        name, ext = os.path.splitext(original_filename.strip())
        cleaned_name = re.sub(r'[^\w]', "", name)
        cleaned_name = cleaned_name.replace(" ", "_")
        return cleaned_name + ext
