from .BaseDataModel import BaseDataModel
from .db_schemes.project import Project
from sqlalchemy import select, func

class ProjectModel(BaseDataModel):

    def __init__(self, db_session: object):
        super().__init__(db_session=db_session)

    # insert data in the database using db_scheme
    async def insert_project(self, project: Project):
        
        self.db_session.add(project)
        await self.db_session.commit()
        await self.db_session.refresh(project)
        return project
    
    # get project id or create new project if not found
    async def get_or_insert_project(self, project_id: str):
        
        statement = select(Project).where(Project.project_id == project_id)
        result = await self.db_session.execute(statement)
        project = result.scalar_one_or_none()

        if project is None:
            project = Project(project_id=project_id)
            project = await self.insert_project(project)
            return project

        return project

