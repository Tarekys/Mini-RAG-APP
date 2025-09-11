from .BaseDataModel import BaseDataModel
from .db_schemes import Project
from .enums import DataBaseEnum

class ProjectModel(BaseDataModel):

    def __init__(self, db_client: object):
        super().__init__(db_client=db_client)
        # تحديد اسم المجموعة في قاعدة البيانات لعمل عمليات ما عليها 
        self.db_collection = self.db_client[DataBaseEnum.COLLECTION_PROJECT_NAME.value]

        # مينفعش انده init_collection_indexes هنا
        # عشان من نوع async  و داله __init__ ماينفعش فيها ال async - عشان كدو ننشئ داله وسيطة

    @classmethod
    async def create_instance(cls, db_client: object):
        instance = cls(db_client=db_client)
        await instance.init_collection_indexes()
        return instance


    async def init_collection_indexes(self):
        all_collections = await self.db_client.list_collection_names()
        # if collection not exists create it
        if DataBaseEnum.COLLECTION_PROJECT_NAME.value not in all_collections:
            self.db_collection = self.db_client[DataBaseEnum.COLLECTION_PROJECT_NAME.value]

            indexes = Project.get_indexes()
            for index in indexes:
                await self.db_collection.create_index(
                    index["key"], 
                    name=index["name"], 
                    unique=index["unique"]
                )


    # insert data in the database using db_scheme
    async def insert_project(self, project: Project):
        
        result = await self.db_collection.insert_one(project.dict(by_alias=True, exclude_unset=True))
        project._id = result.inserted_id

        return project
    
    # get project id or create new project if not found
    # داله find_one : تتوقع القادم يكون قاموس dict

    async def get_or_insert_project(self, project_id: str):
        record = await self.db_collection.find_one({
        "project_id": project_id
        })

        if record is None:
            # create new project using db_scheme -> Project scheme 
            project = Project(project_id=project_id)
            project = await self.insert_project(project)
            return project

        return Project(**record) # convert dict to Project scheme
    

    # create get all projects /pagination : لازم تحتوي على باجنيشن عشان تكون فعاله مع الداتا الكبيره وتقسمها لنتائج في عدة صفحات
    async def get_all_projects(self, page:int=1, page_size:int=10):

        total_decuments = await self.db_collection.count_documents({})

        # حساب عدد الصفحات الكليه
        total_pages = total_decuments // page_size
        if total_decuments % page_size > 0:
            total_pages += 1
        
        # جلب بيانات من قاعدة البيانات
        cursor = self.db_collection.find().skip((page - 1) * page_size).limit(page_size)
        projects= []
        async for document in cursor:
            projects.append(Project(**document))

        return projects, total_pages