from .BaseDataModel import BaseDataModel
from .db_schemes.project import Project
from sqlalchemy import select, func

class ProjectModel(BaseDataModel):

    def __init__(self, db_session: object):
        super().__init__(db_session=db_session)
        self.db_session = db_session

    # insert data
    async def insert_project(self, project: Project):
        async with self.db_session as session: # async with is used to ensure that the session is closed after the transaction is complete
            session.add(project)
            await session.commit()
            await session.refresh(project)

        return project
    
    # get project id or create
    async def get_or_insert_project(self, project_id: str):
        async with self.db_session as session:
            statement = select(Project).where(Project.project_id == project_id)

            result = await session.execute(statement)
            project = result.scalar_one_or_none()

            if project is None:
                project = Project(project_id=project_id)
                session.add(project)
                await session.commit()
                await session.refresh(project)

            return project

    # get all projects
    async def get_all_projects(self, page: int=1, page_size: int=10):
        async with self.db_session as session:

            total_documents = await session.execute(select(
                func.count( Project.project_id )
            ))
            total_documents = total_documents.scalar_one()

            total_pages = total_documents // page_size
            if total_documents % page_size > 0:
                total_pages += 1

            query = select(Project).offset((page - 1) * page_size).limit(page_size)
            result = await session.execute(query)
            projects = result.scalars().all()

            return projects, total_pages
