"""
- !!تجربة الاعتماد على Postman instead of Swagger UI
uvicorn main:app --reload --host 0.0.0.0 --port 5000
- من بداية تصميم ال api , هنشتغل على ملفين api , واحد اساسي و الثاني لتخزين endpoint decorator
- دائما تنتهي كل end point "function" -> return dictionary {key:value}
pip install -r requirements.txt

=> الخطوة التالية : رفع ملف بمواصفات معينة للتطبيق RAG
هننشئ مجلدات لتسهيل تصميم المشروع و جعله باكثر شكل منظم / controller, models, helpers

=> دلوقتي هننظم المشروع اكتر و نضيف ملجدات تحتوي على الثوابت و اللوجك الذي ممكن نستخدمه في اكتر من ملف كود

===>  كل أند بوينت لنفس النوع تصمم في ملف جديد في routers folder, والتشغيل فقط من ملف main.py

=> الخطوة القادمة حتى الان انشاء Endpoint to file processing

=> دلوقتي نحمل mongodb و عمل schemes to => projects, data chunks
    ->  تحتوي السكيميز على القيم المطلوب تواجدها في قاعدة البيانات
    -> سكيما ل project_id لمعرفة اي ملف 
    -> سكيما ل data chunks لتخزين النصوص و الميتا داتا

    
"""

