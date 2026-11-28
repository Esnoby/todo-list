# سامانه مدیریت وظایف (Todo App) — فاز اول: اسپرینت اول و دوم

> **پروژه درس مهندسی نرم‌افزار**  
> **اعضای تیم توسعه:** رضا صفری (Product Owner & Full-Stack / Core Developer) و امیرحسین میرزایی (System Architect & Database Engineer)  
> **متدولوژی توسعه:** چابک (Scrum)  
> **معماری:** شی‌گرا (OOP) و لایه‌ای بر پایه اصول پنج‌گانه SOLID  

---

## ۱. معرفی پروژه
این پروژه یک سامانه مدیریت وظایف تحت وب است که در قالب **اسپرینت اول و اسپرینت دوم** از فاز اول درس مهندسی نرم‌افزار توسعه یافته است:
* **قابلیت‌های اسپرینت اول:** ثبت وظیفه جدید، مشاهده فهرست وظایف، اعتبارسنجی دوطرفه ورودی‌ها و ماندگاری در پایگاه داده SQLite.
* **قابلیت‌های اسپرینت دوم:** ویرایش درجای عنوان و توضیحات وظایف (Inline Edit) همراه با اعتبارسنجی عنوان جدید، تغییر وضعیت وظیفه از «انجام‌نشده» به «انجام‌شده» و بالعکس، حذف وظایف با تایید سریع، مدیریت شرایط نامعتبر (خطای ۴۰۴ وظیفه ناموجود و خطای ۴۲۲ عنوان نامعتبر) و اجرای خودکار تست‌های رگرسیون (`run_tests.bat`).

تمامی فایل‌های پروژه با رعایت کامل **اصول طراحی شی‌گرا (OOP)**، **اصول پنج‌گانه SOLID**، راهنماهای **Modern Web Guidance** و استاندارد کامنت‌گذاری **Color Block** پیاده‌سازی شده‌اند.

---

## ۲. تکنولوژی‌ها و ابزارهای مورد استفاده (Tech Stack)
* **بک‌اند:** Python 3.10+ و FastAPI (شامل ۵ اندپوینت RESTful: `POST`، `GET`، `PUT`، `PATCH` و `DELETE` به همراه مستندات خودکار OpenAPI/Swagger)
* **پایگاه داده:** SQLite + SQLAlchemy ORM (ماندگاری کامل تمامی عملیات ایجاد، ویرایش، تغییر وضعیت و حذف در دیسک محلی)
* **اعتبارسنجی داده و مدیریت خطا:** Pydantic V2 (اعتبارسنجی دوطرفه ورودی‌ها در ایجاد و ویرایش) و مدیریت استثناهای دامنه (`TaskNotFoundError` با کد وضعیت `404`)
* **فرانت‌اند:** HTML5 معنایی، CSS3 مدرن (پالت سرمه‌ای کهکشانی، فیروزه‌ای و کهربایی همراه با لبه‌های سه‌بعدی Specular، کلاس `:user-invalid` و دسترس‌پذیری کامل ARIA)، جاوااسکریپت ماژولار و رابط کاربری راست‌چین (RTL) با فونت Vazirmatn
* **تست خودکار:** Pytest و FastAPI TestClient (پوشش **۱۸ تست واحد، یکپارچگی و رگرسیون** اسپرینت اول و دوم)
* **کنترل نسخه:** Git و GitHub

---

## ۳. معماری سیستم و رعایت اصول SOLID

پروژه به صورت لایه‌ای (Layered Clean Architecture) طراحی شده است:

```text
todo-list/
├── app/
│   ├── domain/                  # موجودیت‌ها، خطاهای دامنه و قراردادهای مستقل بیزینس
│   │   ├── entities.py          # موجودیت TaskEntity و خطای دامنه TaskNotFoundError
│   │   └── interfaces.py        # قراردادهای انتزاعی ITaskRepository و ITaskService
│   ├── infrastructure/          # ارتباط با پایگاه داده و ابزارهای خارجی
│   │   ├── database.py          # پیکربندی اتصال SQLite
│   │   ├── models.py            # مدل جدول وظایف در SQLAlchemy
│   │   └── sqlite_repository.py # پیاده‌سازی ملموس مخزن داده (create, get, update, delete)
│   ├── services/
│   │   └── task_service.py      # لایه منطق بیزینس (TaskService)
│   ├── schemas/
│   │   └── task_schema.py       # DTOها و قوانین اعتبارسنجی ورودی Pydantic
│   ├── api/
│   │   ├── dependencies.py      # تزریق وابستگی‌ها (Dependency Injection)
│   │   └── task_router.py       # اندپوینت‌های RESTful (POST, GET, PUT, PATCH, DELETE)
│   ├── static/                  # رابط کاربری وب، استایل‌ها و اسکریپت‌ها
│   │   ├── index.html
│   │   ├── css/style.css
│   │   └── js/app.js
│   └── main.py                  # نقطه ورود اصلی برنامه FastAPI
├── docs/                        # مستندات کامل فرآیند اسکرام به تفکیک اسپرینت‌ها
│   ├── sprint-1/                # آرشیو مستندات اسپرینت اول (PDF, Word, MD)
│   └── sprint-2/                # مستندات اسپرینت دوم (PDF, Word, MD)
├── tests/                       # مجموعه تست‌های خودکار واحد، یکپارچگی و رگرسیون
│   └── test_tasks.py
├── run.py                       # اسکریپت هوشمند یافتن پورت آزاد و اجرای خودکار برنامه
├── start.bat                    # اسکریپت راه‌اندازی یک‌کلیکی مخصوص ویندوز
├── run_tests.bat                # اسکریپت اجرای خودکار تست‌های رگرسیون (اقدام اصلاحی اسپرینت ۲)
└── requirements.txt             # فهرست وابستگی‌های پایتون
```

---

## ۴. اقلام تحویلی اسکرام (Scrum Deliverables)

### الف) مستندات اسپرینت دوم (`docs/sprint-2/`)
تمام مستندات اسپرینت دوم در سه فرمت **PDF**، **Word (`.docx`)** و **Markdown (`.md`)** در پوشه [`docs/sprint-2/`](docs/sprint-2/) تدوین شده‌اند:

| عنوان مستند (اسپرینت دوم) | نسخه PDF | نسخه Word | نسخه Markdown |
| :--- | :---: | :---: | :---: |
| **مستند ۱:** فهرست محصول به‌روزرسانی‌شده (Updated Product Backlog) | [مشاهده PDF](docs/sprint-2/pdf/1_product_backlog.pdf) | [دانلود Word](docs/sprint-2/word/1_product_backlog.docx) | [مشاهده MD](docs/sprint-2/md/1_product_backlog.md) |
| **مستند ۲:** فهرست اسپرینت دوم و DoD (Sprint 2 Backlog) | [مشاهده PDF](docs/sprint-2/pdf/2_sprint_backlog.pdf) | [دانلود Word](docs/sprint-2/word/2_sprint_backlog.docx) | [مشاهده MD](docs/sprint-2/md/2_sprint_backlog.md) |
| **مستند ۳:** گزارش جلسات هماهنگی تیم (Sync Meetings) | [مشاهده PDF](docs/sprint-2/pdf/3_sync_meetings.pdf) | [دانلود Word](docs/sprint-2/word/3_sync_meetings.docx) | [مشاهده MD](docs/sprint-2/md/3_sync_meetings.md) |
| **مستند ۴:** گزارش جلسه بازبینی اسپرینت دوم (Sprint 2 Review) | [مشاهده PDF](docs/sprint-2/pdf/4_sprint_review.pdf) | [دانلود Word](docs/sprint-2/word/4_sprint_review.docx) | [مشاهده MD](docs/sprint-2/md/4_sprint_review.md) |
| **مستند ۵:** گزارش جلسه بازنگری عملکرد (Sprint 2 Retrospective) | [مشاهده PDF](docs/sprint-2/pdf/5_sprint_retrospective.pdf) | [دانلود Word](docs/sprint-2/word/5_sprint_retrospective.docx) | [مشاهده MD](docs/sprint-2/md/5_sprint_retrospective.md) |
| **گزارش جامع تجمیعی فاز اول (اسپرینت دوم)** | [مشاهده PDF](<docs/sprint-2/pdf/گزارش جامع فاز اول (اسپرینت دوم) - سامانه مدیریت وظایف.pdf>) | [دانلود Word](<docs/sprint-2/word/گزارش جامع فاز اول (اسپرینت دوم) - سامانه مدیریت وظایف.docx>) | [مشاهده MD](<docs/sprint-2/md/گزارش جامع فاز اول (اسپرینت دوم) - سامانه مدیریت وظایف.md>) |

### ب) آرشیو مستندات اسپرینت اول (`docs/sprint-1/`)
تمام مستندات اسپرینت اول در سه فرمت **PDF**، **Word (`.docx`)** و **Markdown (`.md`)** در پوشه [`docs/sprint-1/`](docs/sprint-1/) آرشیو شده‌اند:

| عنوان مستند (اسپرینت اول) | نسخه PDF | نسخه Word | نسخه Markdown |
| :--- | :---: | :---: | :---: |
| **مستند ۱:** فهرست محصول (Product Backlog) | [مشاهده PDF](<docs/sprint-1/pdf/مستند ۱_ فهرست محصول (Product Backlog) - سامانه مدیریت وظایف.pdf>) | [دانلود Word](<docs/sprint-1/word/مستند ۱_ فهرست محصول (Product Backlog) - سامانه مدیریت وظایف.docx>) | [مشاهده MD](docs/sprint-1/md/1_product_backlog.md) |
| **مستند ۲:** فهرست اسپرینت اول و DoD (Sprint Backlog) | [مشاهده PDF](<docs/sprint-1/pdf/مستند ۲_ فهرست اسپرینت اول (Sprint Backlog) - سامانه مدیریت وظایف.pdf>) | [دانلود Word](<docs/sprint-1/word/مستند ۲_ فهرست اسپرینت اول (Sprint Backlog) - سامانه مدیریت وظایف.docx>) | [مشاهده MD](docs/sprint-1/md/2_sprint_backlog.md) |
| **مستند ۳:** گزارش جلسات هماهنگی تیم (Sync Meetings) | [مشاهده PDF](<docs/sprint-1/pdf/مستند ۳_ گزارش جلسات هماهنگی تیم (Sync Meetings) - سامانه مدیریت وظایف.pdf>) | [دانلود Word](<docs/sprint-1/word/مستند ۳_ گزارش جلسات هماهنگی تیم (Sync Meetings) - سامانه مدیریت وظایف.docx>) | [مشاهده MD](docs/sprint-1/md/3_sync_meetings.md) |
| **مستند ۴:** گزارش جلسه بازبینی اسپرینت اول (Sprint Review) | [مشاهده PDF](<docs/sprint-1/pdf/مستند ۴_ گزارش جلسه بازبینی اسپرینت اول (Sprint Review) - سامانه مدیریت وظایف.pdf>) | [دانلود Word](<docs/sprint-1/word/مستند ۴_ گزارش جلسه بازبینی اسپرینت اول (Sprint Review) - سامانه مدیریت وظایف.docx>) | [مشاهده MD](docs/sprint-1/md/4_sprint_review.md) |
| **مستند ۵:** گزارش جلسه بازنگری عملکرد (Sprint Retrospective) | [مشاهده PDF](<docs/sprint-1/pdf/مستند ۵_ گزارش جلسه بازنگری عملکرد (Sprint Retrospective) - سامانه مدیریت وظایف.pdf>) | [دانلود Word](<docs/sprint-1/word/مستند ۵_ گزارش جلسه بازنگری عملکرد (Sprint Retrospective) - سامانه مدیریت وظایف.docx>) | [مشاهده MD](docs/sprint-1/md/5_sprint_retrospective.md) |
| **گزارش جامع تجمیعی فاز اول (اسپرینت اول)** | [مشاهده PDF](<docs/sprint-1/pdf/گزارش جامع فاز اول (اسپرینت اول) .pdf>) | [دانلود Word](<docs/sprint-1/word/گزارش جامع فاز اول (اسپرینت اول) .docx>) | [مشاهده MD](<docs/sprint-1/md/پروژه درس مهندسی نرم_افزار — گزارش جامع فاز اول (اسپرینت اول) - سامانه مدیریت وظایف.md>) |

---

## ۵. راهنمای نصب و راه‌اندازی سریع پروژه

### پیش‌نیاز:
* نصب بودن **Python 3.10** یا بالاتر روی سیستم

### روش اول: اجرای یک‌کلیکی در ویندوز (ساده‌ترین روش)
کافی است روی فایل **`start.bat`** در پوشه اصلی پروژه دبل‌کلیک کنید (یا در ترمینال عبارت `.\start.bat` را اجرا نمایید).  
این اسکریپت به صورت خودکار:
1. محیط مجازی (`.venv`) را در صورت نبودن می‌سازد و پکیج‌ها را نصب می‌کند.
2. یک پورت آزاد روی سیستم پیدا می‌کند تا تداخلی با پورت‌های رزرو ویندوز پیش نیاید.
3. سرور را اجرا کرده و مرورگر را به صورت خودکار باز می‌کند.

### روش دوم: اجرای دستی از طریق ترمینال (ویندوز، لینوکس، مک)
* **گام اول — ساخت محیط مجازی و نصب وابستگی‌ها:**
  * دستور ساخت محیط مجازی: `python -m venv .venv`
  * دستور نصب پکیج‌ها: `pip install -r requirements.txt`
* **گام دوم — اجرای هوشمند برنامه:**
  * دستور اجرا: `python run.py`
* **آدرس مستندات تعاملی API (Swagger UI):** پس از اجرای سرور در مسیر `/docs` (مثلاً `http://127.0.0.1:8000/docs` یا `http://127.0.0.1:8100/docs`) در دسترس است.

---

## ۶. اجرای تست‌های خودکار و رگرسیون (Automated Tests)
برای اجرای تمام **۱۸ تست واحد، یکپارچگی و رگرسیون** پروژه با Pytest:
* **روش یک‌کلیکی در ویندوز:** دبل‌کلیک بر روی فایل **`run_tests.bat`**
* **روش ترمینال:** `pytest -v` (یا `.venv\Scripts\python -m pytest -v`)
