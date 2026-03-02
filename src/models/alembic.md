```bash
pip install alembic psycopg2-binary
```

```bash
alembic init migrations , alembic init alembic
```

```bash
sqlalchemy.url = postgresql://USER:PASSWORD@localhost:5432/DB_NAME
```

```python
import sys
from os.path import splitext, realpath, dirname, join

# 1. إضافة مسار المشروع لـ Python ليتمكن من رؤية مجلد src
sys.path.append(join(dirname(realpath(__file__)), '..'))

# 2. استيراد كائن Base من ملفك الأساسي
from src.models.BaseDataModel import Base 

# 3. استيراد الموديلات من مجلد db_schemes ليعرفها Alembic
from src.models.db_schemes import project, data_source, data_chunk

# 4. تعيين مادة البيانات (Metadata)
target_metadata = Base.metadata
```

```bash
alembic revision --autogenerate -m "description message" : إنشاء ملف التغيير التلقائي

alembic upgrade head : تحديث القاعدة: تنفيذ التغييرات فعلياً على PostgreSQL

alembic downgrade -1 : إلغاء آخر تغيير

alembic history : عرض جميع النسخ السابقة

alembic current : معرفة النسخة المطبقة حالياً في القاعدة

```

