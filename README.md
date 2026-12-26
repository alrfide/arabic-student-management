<!-- cover-section:start -->
<p align="center"><img src="docs/cover.png" alt="نظام إدارة الطلاب — Arabic Student Management" width="100%"></p>

## نظام إدارة الطلاب — Arabic Student Management

نظام إدارة طلاب وصفوف عربي RTL يعمل دون إنترنت.

**▶ نموذج حي يعمل:** https://alrfide.github.io/arabic-student-management/ — سجّل حضوراً، أضف درجة، وادفع قسط رسوم وجرّب منع تجاوز المستحق.

### المشكلة
مدارس تدير الحضور والدرجات والرسوم بسجلات ورقية متعبة وبطيئة.

### الحل
طلاب وصفوف وأولياء أمور، حضور يومي بنسبة لكل طالب، درجات مرجّحة ومعدل مئوي، ترتيب أوائل، رسوم ودفعات جزئية، تقرير صف بضغطة.

### أمثلة ومميزات
- الأول ٩٦٪، نسبة حضور الصف، رسوم متبقية لكل طالب.

**التقنيات:** Python قياسي + SQLite، JSON API، واجهة عربية.

> Arabic RTL student & class management: students, classes, parents, daily attendance with percentages, weighted grades, class ranking, fees and partial payments, one-click class report.

---
<!-- cover-section:end -->

# نظام إدارة طلاب عربي | Arabic Student Management System

نظام إدارة طلاب وصفوف عربي RTL في ملف Python واحد، بلا أي مكتبات
خارجية (`http.server` + `sqlite3`)، يعمل دون إنترنت.

An Arabic RTL student & class management system in one Python file,
standard library only, runs offline.

## المزايا | Features

- طلاب وصفوف وأرقام أولياء أمور
- حضور يومي مع نسبة حضور لكل طالب
- درجات بأوزان وحدود قصوى مختلفة، ومعدل مئوي مرجّح دقيق بـ`Decimal`
- ترتيب الصف بالأوائل مع نسبة الحضور
- رسوم ودفعات جزئية مع منع تجاوز المستحق، وتقرير صف شامل
  (المعدل العام، الأول، الرسوم المتبقية)
- JSON API كاملة وحماية HTML escaping

## التشغيل | Run

```bash
python3 src/school.py           # http://localhost:8000
PORT=9000 SCHOOL_DB=my.db python3 src/school.py
```

## API

| الطلب | الوصف |
|---|---|
| `POST /api/students` | طالب `{name, class, guardian_phone}` |
| `POST /api/attendance` | حضور `{student_id, day, present}` |
| `POST /api/grades` | درجة `{student_id, subject, score, max_score, weight}` |
| `GET /api/ranking?class=` | ترتيب الصف |
| `POST /api/fees` / `POST /api/fees/pay` | رسوم ودفعات |
| `GET /api/report?class=` | تقرير الصف |

## الاختبارات | Tests

```bash
python3 -m unittest discover -s tests -v   # 7 tests
```

## حدود صريحة وتوسعات مدفوعة | Limits & paid extensions

نموذج عرض لمدرسة/مركز واحد بلا حسابات مستخدمين ولا جداول حصص.
توسعات عند الطلب: بوابة ولي أمر، إشعارات واتساب للغياب والنتائج،
شهادات PDF، جداول دراسية، تعدد فروع، ونشر سحابي.
للتواصل: github.com/alrfide

MIT License © 2026 Abdulaleem Al-Rofaid

---

## اطلب نظاماً مشابهاً لنشاطك

أبني مواقع وأنظمة عربية RTL للمطاعم والمتاجر والعيادات والمعاهد: صفحة طلب واتساب، منيو QR، حجز مواعيد، لوحة تحكم، أو شات بوت دعم — بتصميم بهوية نشاطك وتسليم سريع.

- واتساب: https://wa.me/967771796368
- ملفي وخدماتي على Contra: https://contra.com/abdulaleem_alrfide_gvhbctkn
