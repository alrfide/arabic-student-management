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
