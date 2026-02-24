"""
تجربة الاعتماد على Postman instead of Swagger UI
cd src
uvicorn main:app --reload --host 0.0.0.0 --port 5000
- من بداية تصميم ال api , هنشتغل على ملفين api , واحد اساسي و الثاني لتخزين endpoint decorator

- دائما تنتهي كل end point "function" -> return dictionary {key:value}

pip install -r requirements.txt
========================================================

# الخطوة التالية : رفع ملف بمواصفات معينة للتطبيق RAG
هننشئ مجلدات لتسهيل تصميم المشروع و جعله باكثر شكل منظم / controller, models, helpers

    - controller :  Python Functions اي شئ متعلق بالمنطق يعني الدوال
    - models : أي شئ متعلق بقاعدة  البيانات - والسكيما بستخدام Pydantic
    - helpers : أي شئ متعلق بالثوابت و اللوجك الذي ممكن نستخدمه في اكتر من ملف كود

## دلوقتي هننظم المشروع اكتر و نضيف ملجدات تحتوي على الثوابت و اللوجك الذي ممكن نستخدمه في اكتر من ملف كود

## كل أند بوينت لنفس النوع تصمم في ملف جديد في routers folder, والتشغيل فقط من ملف main.py

## الخطوة القادمة حتى الان انشاء Endpoint to file processing

# دلوقتي نحمل mongodb و عمل schemes to => projects, data chunks
    ->  تحتوي السكيميز على القيم المطلوب تواجدها في قاعدة البيانات
    -> سكيما ل project_id لمعرفة اي ملف 
    -> سكيما ل data chunks لتخزين النصوص و الميتا داتا

### Video 10, هنعرف كلاس (ملفات كودنج) لكل collection = table in sql يحتوي على العمليات التي يمكن تنفيذها عليه 
    - project storage: تخزين ملفات عن الملف الذي يرفع و رقم ال id - به في قاعدة البيانات
        ProjectModel.py and add to data.py
    - data chunks storage: تخزين النصوص التي يتم استخراجها من الملفات التي تم رفعها
        DataChunkModel.py بنفس المنطق
         هيتم تخزين البيانات على هيئة many batch مش واحدة واحدة
         
### اضافة داله لحف كل التشكنس في ملف ChunkModel.py at do_reset = 1 > delete all chunks
    - لكنها لا تعمل بعد بسبب مشاكل في project id when switch from project._id to project.id
    
## محاولة اضافة كلمة مرور و اسم مستخدم لقاعدة البيانات و فشلت المحاولة
### Mongo Index: لجعل البحث سريع - نضيف فهرس للبيانات 
-> مثلا الفهرس على رقم الفايل يعيد كل ال - chunks لهذا الفايل

### انشاء سكيما ل data source - لتخزين معلومات عن الملف او اللينك اللي هيتم اخذ منه البيانات و عمل الاستخراج وباقي العمليات

### Data Enhancement: 
1. بدل من تمرير اسم الملف في كل مرة مع اسم الفايل في process_data_endpoint
    -> ممكن اكتفي بتمرير اسم الفايل فقط project_id=1,2,3,...ect
    -> وهو يجيب كل الملفات المرتبطة به من قاعدة البيانات
    -> التعديل الاخر هنضيف عامود جديد في datachunk collection - خاص ب project file of every chunk
"""