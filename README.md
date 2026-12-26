# سامانه مدیریت وظایف (Todo App) — فاز اول، دوم و سوم

> **پروژه درس مهندسی نرم‌افزار**  
> **اعضای تیم:** رضا صفری (Product Owner & Full-Stack / Core Developer) و امیرحسین میرزایی (System Architect & Database Engineer)  
> **متدولوژی و فرایند:** چابک (Scrum) در فاز اول + ارزیابی کیفیت ISO/IEC 25010 و آزمون جامع در فاز دوم + مدیریت پیکربندی، تغییر و انتشار (`Git`/`GitHub`) در فاز سوم  
> **معماری:** شی‌گرا (OOP) و لایه‌ای بر پایه اصول پنج‌گانه SOLID  

---

## ۱. معرفی پروژه
این پروژه یک سامانه مدیریت وظایف تحت وب است که طی سه فاز متوالی در درس مهندسی نرم‌افزار توسعه، ارزیابی، آزموده و تحت مدیریت تغییر نسخه‌گذاری شده است:
* **فاز اول (اسپرینت اول و دوم — توسعه چابک با اسکرام):**
  * ثبت وظیفه جدید، مشاهده فهرست وظایف با تاریخ شمسی، ویرایش درجای عنوان و توضیحات (`Inline Edit`)، تغییر وضعیت رفت و برگشتی («انجام‌نشده» ↔ «انجام‌شده»)، حذف وظایف با تایید سریع درجا، اعتبارسنجی دوطرفه طول کاراکترها و رد فاصله خالی، مدیریت خطاهای `404`/`422` و ماندگاری در پایگاه داده SQLite.
* **فاز دوم (ارزیابی کیفیت و آزمون نرم‌افزار — خط مبنای `v1.0.0`):**
  * ارزیابی کیفیت بر اساس مدل **ISO/IEC 25010** (ویژگی‌های Functional Suitability، Reliability و Usability).
  * بازبینی فنی کد (Code Review)، شناسایی ۴ خطای واقعی (`DEF-01` تا `DEF-04`) شامل رفع آسیب‌پذیری DOM XSS، همگام‌سازی استاندارد UTC (`Z`)، بازگردانی ایمن تراکنش SQLite و نمایش خوانای خطاها، همراه با افزودن هدرهای امنیتی HTTP.
  * طراحی ۱۶ مورد آزمون رسمی با تکنیک‌های **Equivalence Partitioning (EP)** و **Boundary Value Analysis (BVA)** و خودکارسازی **۲۰ تست واحد، یکپارچگی، امنیت و رگرسیون** در Pytest.
* **فاز سوم (مدیریت پیکربندی، تغییر و انتشار — نسخه `v1.1.0`):**
  * ثبت خط مبنای **`v1.0.0`** و درخواست تغییر **`CR-1` (`Issue #1`)** همراه با تحلیل تأثیر تغییر (`Impact Analysis`) در GitHub.
  * پیاده‌سازی قابلیت **تعیین اولویت وظایف (`Task Priority`)** با سه سطح `Low`، `Medium` (پیش‌فرض) و `High` در ثبت، ویرایش درجا، نمایش نشان در فهرست و پایگاه‌داده SQLite.
  * افزودن **مهاجرت خودکار و تکرارپذیر پایگاه‌داده (`run_migrations`)** جهت حفظ وظایف نسخه قبلی با اولویت پیش‌فرض `Medium` و گسترش آزمون‌های خودکار به **۲۵ تست موفق (`100% Passed`)**.

---

## ۲. تکنولوژی‌ها و ابزارهای مورد استفاده (Tech Stack)
* **بک‌اند:** Python 3.10+ و FastAPI (۵ اندپوینت RESTful: `POST`، `GET`، `PUT`، `PATCH` و `DELETE` به همراه میان‌افزار هدرهای امنیتی و مستندات Swagger)
* **پایگاه داده:** SQLite + SQLAlchemy ORM (ماندگاری کامل، مهاجرت خودکار و تکرارپذیر `run_migrations`، محافظت تراکنش با `rollback` و مرتب‌سازی قطعی)
* **اعتبارسنجی داده و مدیریت خطا:** Pydantic V2 (محدودیت ۳ تا ۱۰۰ کاراکتر عنوان، حداکثر ۵۰۰ کاراکتر توضیحات، رد اسپیس خالی و اعتبارسنجی سطوح اولویت `Low`/`Medium`/`High` با کد `422`) و `TaskNotFoundError` با کد `404`
* **فرانت‌اند:** HTML5 معنایی، CSS3 مدرن (پالت سرمه‌ای کهکشانی، فیروزه‌ای و کهربایی همراه با لبه‌های سه‌بعدی Specular، کلاس `:user-invalid`، انتخاب‌گر رادیویی دسترس‌پذیر اولویت و شمارنده زنده کاراکتر)، جاوااسکریپت ماژولار و رابط راست‌چین (RTL) با فونت Vazirmatn
* **تست خودکار:** Pytest و FastAPI TestClient (پوشش **۲۵ تست خودکار واحد، یکپارچگی، مهاجرت پایگاه‌داده، امنیتی و رگرسیون** با موفقیت ۱۰۰٪)
* **کنترل نسخه:** Git و GitHub

---

## ۳. معماری سیستم و ساختار پروژه

```text
todo-list/
├── app/
│   ├── domain/                  # موجودیت‌ها، ثابت‌های طول، خطاها و اینترفیس‌های SOLID
│   │   ├── entities.py          # TaskEntity، محدودیت‌های طول و TaskNotFoundError
│   │   └── interfaces.py        # قراردادهای انتزاعی ITaskRepository و ITaskService
│   ├── infrastructure/          # ارتباط با پایگاه داده و مدیریت تراکنش‌ها
│   │   ├── database.py          # پیکربندی اتصال SQLite
│   │   ├── models.py            # مدل جدول وظایف در SQLAlchemy
│   │   └── sqlite_repository.py # مخزن داده با مرتب‌سازی قطعی و rollback ایمن
│   ├── services/
│   │   └── task_service.py      # لایه منطق بیزینس (TaskService)
│   ├── schemas/
│   │   └── task_schema.py       # DTOها، اعتبارسنجی Pydantic و سریالایزر UTC
│   ├── api/
│   │   ├── dependencies.py      # تزریق وابستگی‌ها (Dependency Injection)
│   │   └── task_router.py       # اندپوینت‌های RESTful (POST, GET, PUT, PATCH, DELETE)
│   ├── static/                  # رابط کاربری وب، استایل‌ها و اسکریپت‌ها
│   │   ├── index.html
│   │   ├── css/style.css
│   │   └── js/app.js
│   └── main.py                  # برنامه FastAPI و میان‌افزار هدرهای امنیتی
├── docs/                        # مستندات کامل فاز اول و فاز دوم
│   ├── sprint-1/                # آرشیو مستندات اسپرینت اول (PDF, Word, MD)
│   ├── sprint-2/                # مستندات اسپرینت دوم (PDF, Word, MD)
│   └── phase-2/                 # مستندات ارزیابی کیفیت و آزمون نرم‌افزار (فاز دوم)
├── tests/                       # مجموعه ۲۰ تست خودکار واحد، یکپارچگی، امنیت و رگرسیون
│   └── test_tasks.py
├── run.py                       # اسکریپت هوشمند یافتن پورت آزاد و اجرای خودکار برنامه
├── start.bat                    # اسکریپت راه‌اندازی یک‌کلیکی مخصوص ویندوز
├── run_tests.bat                # اسکریپت اجرای خودکار تست‌های رگرسیون
└── requirements.txt             # فهرست وابستگی‌های پایتون
```

---

## ۴. مستندات تحویلی پروژه (`docs/`)

### الف) مستندات فاز سوم — مدیریت پیکربندی، تغییر و انتشار (`docs/phase-3/`)

| عنوان مستند (فاز سوم) | نسخه Markdown |
| :--- | :---: |
| **مستند ۱:** فهرست اقلام پیکربندی و خط مبنا (`v1.0.0`) | [مشاهده MD](docs/phase-3/1_configuration_items.md) |
| **مستند ۲:** درخواست تغییر (`CR-1`) و تحلیل تأثیر تغییر | [مشاهده MD](docs/phase-3/2_change_request_and_impact_analysis.md) |
| **مستند ۳:** گزارش آزمون اولویت، مهاجرت پایگاه‌داده و رگرسیون (`25/25`) | [مشاهده MD](docs/phase-3/3_test_and_migration_report.md) |
| **مستند ۴:** پیش‌نویس یادداشت انتشار نسخه `v1.1.0` | [مشاهده MD](docs/phase-3/4_release_notes_v1.1.0.md) |

### ب) مستندات فاز دوم — ارزیابی کیفیت و آزمون نرم‌افزار (`docs/phase-2/`)

| عنوان مستند (فاز دوم) | نسخه PDF | نسخه Word | نسخه Markdown |
| :--- | :---: | :---: | :---: |
| **گزارش ۱:** ارزیابی کیفیت نرم‌افزار بر اساس ISO/IEC 25010 | [مشاهده PDF](docs/phase-2/pdf/1_quality_evaluation.pdf) | [دانلود Word](docs/phase-2/word/1_quality_evaluation.docx) | [مشاهده MD](docs/phase-2/md/1_quality_evaluation.md) |
| **گزارش ۲:** بازبینی فنی نرم‌افزار (Code Review) | [مشاهده PDF](docs/phase-2/pdf/2_code_review_report.pdf) | [دانلود Word](docs/phase-2/word/2_code_review_report.docx) | [مشاهده MD](docs/phase-2/md/2_code_review_report.md) |
| **گزارش ۳:** برنامه آزمون نرم‌افزار (Test Plan) | [مشاهده PDF](docs/phase-2/pdf/3_test_plan.pdf) | [دانلود Word](docs/phase-2/word/3_test_plan.docx) | [مشاهده MD](docs/phase-2/md/3_test_plan.md) |
| **گزارش ۴:** طراحی موارد آزمون (۱۶ مورد آزمون رسمی EP & BVA) | [مشاهده PDF](docs/phase-2/pdf/4_test_cases.pdf) | [دانلود Word](docs/phase-2/word/4_test_cases.docx) | [مشاهده MD](docs/phase-2/md/4_test_cases.md) |
| **گزارش ۵:** مدیریت خطاها و آزمون رگرسیون (`DEF-01` تا `DEF-04`) | [مشاهده PDF](docs/phase-2/pdf/5_defect_and_regression_report.pdf) | [دانلود Word](docs/phase-2/word/5_defect_and_regression_report.docx) | [مشاهده MD](docs/phase-2/md/5_defect_and_regression_report.md) |
| **گزارش ۶:** گزارش نهایی و تحلیل نتایج آزمون | [مشاهده PDF](docs/phase-2/pdf/6_final_test_report.pdf) | [دانلود Word](docs/phase-2/word/6_final_test_report.docx) | [مشاهده MD](docs/phase-2/md/6_final_test_report.md) |
| **گزارش جامع تجمیعی فاز دوم** | [مشاهده PDF](<docs/phase-2/pdf/گزارش جامع فاز دوم - ارزیابی کیفیت و آزمون نرم_افزار.pdf>) | [دانلود Word](<docs/phase-2/word/گزارش جامع فاز دوم - ارزیابی کیفیت و آزمون نرم_افزار.docx>) | [مشاهده MD](<docs/phase-2/md/گزارش جامع فاز دوم - ارزیابی کیفیت و آزمون نرم‌افزار.md>) |

### ب) مستندات اسپرینت دوم (`docs/sprint-2/`)

| عنوان مستند (اسپرینت دوم) | نسخه PDF | نسخه Word | نسخه Markdown |
| :--- | :---: | :---: | :---: |
| **مستند ۱:** فهرست محصول به‌روزرسانی‌شده (Updated Product Backlog) | [مشاهده PDF](docs/sprint-2/pdf/1_product_backlog.pdf) | [دانلود Word](docs/sprint-2/word/1_product_backlog.docx) | [مشاهده MD](docs/sprint-2/md/1_product_backlog.md) |
| **مستند ۲:** فهرست اسپرینت دوم و DoD (Sprint 2 Backlog) | [مشاهده PDF](docs/sprint-2/pdf/2_sprint_backlog.pdf) | [دانلود Word](docs/sprint-2/word/2_sprint_backlog.docx) | [مشاهده MD](docs/sprint-2/md/2_sprint_backlog.md) |
| **مستند ۳:** گزارش جلسات هماهنگی تیم (Sync Meetings) | [مشاهده PDF](docs/sprint-2/pdf/3_sync_meetings.pdf) | [دانلود Word](docs/sprint-2/word/3_sync_meetings.docx) | [مشاهده MD](docs/sprint-2/md/3_sync_meetings.md) |
| **مستند ۴:** گزارش جلسه بازبینی اسپرینت دوم (Sprint 2 Review) | [مشاهده PDF](docs/sprint-2/pdf/4_sprint_review.pdf) | [دانلود Word](docs/sprint-2/word/4_sprint_review.docx) | [مشاهده MD](docs/sprint-2/md/4_sprint_review.md) |
| **مستند ۵:** گزارش جلسه بازنگری عملکرد (Sprint 2 Retrospective) | [مشاهده PDF](docs/sprint-2/pdf/5_sprint_retrospective.pdf) | [دانلود Word](docs/sprint-2/word/5_sprint_retrospective.docx) | [مشاهده MD](docs/sprint-2/md/5_sprint_retrospective.md) |
| **گزارش جامع تجمیعی فاز اول (اسپرینت دوم)** | [مشاهده PDF](<docs/sprint-2/pdf/گزارش جامع فاز اول (اسپرینت دوم) - سامانه مدیریت وظایف.pdf>) | [دانلود Word](<docs/sprint-2/word/گزارش جامع فاز اول (اسپرینت دوم) - سامانه مدیریت وظایف.docx>) | [مشاهده MD](<docs/sprint-2/md/گزارش جامع فاز اول (اسپرینت دوم) - سامانه مدیریت وظایف.md>) |

### ج) آرشیو مستندات اسپرینت اول (`docs/sprint-1/`)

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
این اسکریپت به صورت خودکار محیط مجازی (`.venv`) را می‌سازد، پکیج‌ها را نصب می‌کند، پورت آزاد سیستم را می‌یابد و برنامه را در مرورگر باز می‌کند.

### روش دوم: اجرای دستی از طریق ترمینال (ویندوز، لینوکس، مک)
1. ساخت محیط مجازی: `python -m venv .venv`
2. نصب وابستگی‌ها: `pip install -r requirements.txt`
3. اجرای برنامه: `python run.py`
4. **آدرس مستندات تعاملی API (Swagger UI):** در مسیر `/docs` (مثلاً `http://127.0.0.1:8000/docs` یا `http://127.0.0.1:8100/docs`) در دسترس است.

---

## ۶. اجرای آزمون‌های خودکار و رگرسیون (Automated Tests)
کد کامل آزمون‌های خودکار در فایل [`tests/test_tasks.py`](tests/test_tasks.py) قرار دارد و **۲۵ تست خودکار** (شامل آزمون‌های واحد، یکپارچگی EP/BVA، اولویت وظایف، سازگاری مهاجرت پایگاه‌داده از `v1.0.0`، ماندگاری، امنیت XSS و رگرسیون) را پوشش می‌دهد.

### روش‌های اجرای آزمون:
1. **روش یک‌کلیکی در ویندوز:** دبل‌کلیک بر روی فایل **`run_tests.bat`** در ریشه پروژه.
2. **اجرا از طریق ترمینال (با محیط مجازی فعال):**
   `pytest -v`
3. **اجرا در ویندوز بدون نیاز به فعال‌سازی محیط مجازی:**
   `.venv\Scripts\python -m pytest -v`
