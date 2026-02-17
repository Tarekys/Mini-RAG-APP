# Migration to PostgreSQL (Async/SQLAlchemy)

This document summarizes the changes made to migrate the backend from MongoDB (Motor) to PostgreSQL (AsyncPG + SQLAlchemy).

## key Changes

### 1. Dependencies and Configuration
*   **`requirements.txt`**: Added `sqlalchemy[asyncio]`, `asyncpg`. Removed `motor`, `sqlmodel`.
*   **`.env` & `src/helpers/config.py`**: Replaced `MONGODB_URL` with `DATABASE_URL` (PostgreSQL connection string).
*   **`src/helpers/database.py`**: Created to manage the async database engine (`create_async_engine`) and session factory.

### 2. Database Models (Schemas)
*   **`src/models/db_schemes/`**: Converted Pydantic models to SQLAlchemy ORM classes (`Base`).
    *   `project.py` -> Table `project`
    *   `data_source.py` -> Table `datasource`
    *   `data_chunk.py` -> Table `datachunk`

### 3. Data Access Layer (DAL)
*   **`src/models/BaseDataModel.py`**: Updated constructor to accept `AsyncSession` instead of `db_client`.
*   **`src/models/ProjectModel.py`, `DataSourceModel.py`, `ChunkModel.py`**: Rewrote queries using SQLAlchemy syntax (`select`, `insert`, `delete`) instead of MongoDB commands.

### 4. API & Routers
*   **`src/main.py`**: Updated lifespan to initialize database tables on startup (`Base.metadata.create_all`).
*   **`src/routers/data.py`**: Updated dependencies to inject `db_session` into endpoints instead of `db_client`.

باختصار:

المكتبات (
* requirements.txt
): استبدلنا motor بـ sqlalchemy و asyncpg.
* الإعدادات 
database.py
: أنشأنا ملف للتحكم في الاتصال بقاعدة البيانات.

* الموديلات (models/db_schemes): حولنا الموديلات من Pydantic إلى جداول SQL SQLAlchemy. 

* الاستعلامات (
models/ProjectModel.py
 وغيرها): أعدنا كتابة دوال البحث والإضافة لتستخدم SQL (select, 
insert
) بدلاً من MongoDB.
الـ Main والـ Routers: قمنا بربط كل شيء بـ db_session.