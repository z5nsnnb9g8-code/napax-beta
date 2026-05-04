NAPAx Beta v1.1 - خطوات التشغيل والنشر

1) التشغيل المحلي على VS Code:
   pip install -r requirements.txt
   python app.py
   افتحي: http://127.0.0.1:5000

2) فحص الباك اند:
   http://127.0.0.1:5000/health
   http://127.0.0.1:5000/api/beta-status?city=جدة

3) النشر على GitHub ثم Render:
   - ارفعي الملفات كلها إلى Repository في GitHub.
   - Render > New > Web Service > اختاري repository.
   - Build Command: pip install -r requirements.txt
   - Start Command: gunicorn app:app

4) بعد نجاح Render:
   افتحي رابط Render ثم جرّبي /health و /api/prediction?city=جدة

ملاحظة مهمة:
هذه نسخة Beta جاهزة للعرض: فيها Flask Backend + API + محاكاة AI + أقرب مسعف + خرائط Google مدمجة. البيانات الحالية تجريبية/محاكاة ذكية، ويمكن لاحقًا ربطها بمصادر رسمية أو قاعدة بيانات.
