# تقرير مفصل: مشكلة OpenAI API Key مع Groq

## الملخص التنفيذي
كان التطبيق يفشل في الاتصال بـ Groq API رغم إعداد مفتاح API صحيح في ملف `.env`. المشكلة كانت أن متغير بيئة نظامي (Windows Environment Variable) يتجاوز إعدادات ملف `.env`.

---

## 1. أعراض المشكلة

### الخطأ الظاهر
```
openai.AuthenticationError: Error code: 401 - {'error': {'message': 'Invalid API Key', 'type': 'invalid_request_error', 'code': 'invalid_api_key'}}
```

### السلوك الغريب
- المفتاح في `.env` يبدأ بـ `gsk_` (مفتاح Groq صحيح)
- لكن التطبيق يقرأ مفتاحاً يبدأ بـ `sk-proj-` (مفتاح OpenAI مختلف)
- PowerShell يؤكد أن مفتاح Groq يعمل: `curl https://api.groq.com/openai/v1/models`

---

## 2. الجذر المشكلة (Root Cause)

### المشكلة: ترتيب تحميل المتغيرات البيئية

#### كيفية عمل pydantic-settings
مكتبة `pydantic-settings` تتبع هذا الترتيب لقراءة الإعدادات:
1. **متغيرات بيئة النظام** (`os.environ`) - الأولوية القصوى
2. **ملف `.env`** - إذا لم يُوجد في النظام

#### المشكلة المُحددة
كان هناك متغير بيئة **مستخدم** (User Environment Variable) في Windows:
```powershell
[Environment]::GetEnvironmentVariable('OPENAI_API_KEY', 'User')
# Output: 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
```

هذا المتغير النظامي **يتجاوز** أي قيمة في ملف `.env` لأن pydantic يقرأ `os.environ` أولاً.

### لماذا لم يُحلّ بالمحاولات الأولى؟

#### المحاولة 1: تحديث os.environ في main.py
```python
os.environ['OPENAI_API_KEY'] = settings.OPENAI_API_KEY
```
**الفشل**: `settings` تم إنشاؤها **قبل** تحديث `os.environ`، فاحتفظت بالقيمة القديمة.

#### المحاولة 2: استخدام dotenv_values()
```python
env_values = dotenv_values(env_path)
for key, value in env_values.items():
    os.environ[key] = value
```
**الفشل**: نفس السبب - `get_settings()` تُستدعى بعد ذلك وقد تستخدم قيمة مخبأة.

---

## 3. الحل النهائي

### المبدأ: التحميل المبكر (Early Loading)
يجب أن يُحمّل `.env` **قبل** استيراد `get_settings()` أو أي كود يعتمد على الإعدادات.

### التغيير 1: helpers/config.py
```python
from pydantic_settings import BaseSettings
from dotenv import load_dotenv  # NEW
import os  # NEW

# Load .env file and override system environment variables BEFORE Settings class
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(env_path, override=True)  # override=True يرغم تجاوز النظام

class Settings(BaseSettings):
    ...
```

### التغيير 2: main.py
حُذفت كل محاولات تحميل `.env` يدوياً (أصبحت زائدة):
```python
# REMOVED: from dotenv import load_dotenv
# REMOVED: import os
# REMOVED: All manual .env loading code

@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()  # الآن تقرأ القيم الصحيحة من .env
    ...
```

### لماذا نجح هذا الحل؟
1. `load_dotenv(override=True)` يُشغّل عند **استيراد** `config.py`
2. هذا يحدث قبل `get_settings()`
3. `override=True` يجبر `os.environ` على استخدام قيم `.env`
4. عندما يُنشئ `Settings()`، يجد القيم المُحدّثة بالفعل

---

## 4. الدروس المستفادة

### للمطورين
1. **دائماً استخدم `override=True`** مع `load_dotenv()` في مشاريعك
2. **حمّل `.env` في أقرب نقطة ممكنة** (أفضل في ملف الإعدادات نفسه)
3. **تحقق من متغيرات البيئة النظامية** عندما لا تعمل القيم كما هو متوقع:
   ```powershell
   [Environment]::GetEnvironmentVariable('VAR_NAME', 'User')
   [Environment]::GetEnvironmentVariable('VAR_NAME', 'Machine')
   ```

### للبنية التحتية
- متغيرات بيئة النظام مفيدة للإنتاج، لكنها قد تسبب ارتباكاً في التطوير المحلي
- استخدم أسماء متغيرات فريدة لكل بيئة (مثلاً `DEV_OPENAI_API_KEY`)

---

## 5. الملفات المُعدّلة

| الملف | التغيير |
|-------|---------|
| `src/helpers/config.py` | إضافة `load_dotenv(override=True)` قبل تعريف `Settings` |
| `src/main.py` | إزالة كل الكود الزائد لتحميل `.env` |

---

## 6. الخلاصة

المشكلة لم تكن في الكود أو مفتاح API، بل في **ترتيب تحميل الإعدادات** و**تجاوز متغيرات النظام**. الحل يكمن في تحميل `.env` مبكراً بخيار `override=True` لضمان تفوق إعدادات الملف على متغيرات البيئة النظامية.
