from .BaseController import BaseController 
from fastapi import  Depends, UploadFile
from models import ResponseMessages # constants for response messages
import os

class ProjectController(BaseController):
    def __init__(self):
        super().__init__()
    
    def get_project_path(self, project_id: str):
        project_dir = os.path.join(
            self.files_dir, project_id
        )

        if not os.path.exists(project_dir): # لو المسار مش موجود انشأ مسار انت
            os.makedirs(project_dir)
        
        return project_dir
    
    