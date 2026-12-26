# مستند ۲ (فاز سوم): درخواست تغییر (`CR-1`) و تحلیل تأثیر تغییر

> **شناسه درخواست تغییر:** `CR-1` (`Issue #1` در GitHub)  
> **پیوند Issue:** `https://github.com/Esnoby/todo-list/issues/1`  
> **خط مبنای مرجع:** `v1.0.0` (کامیت `e443bb7`)  
> **شاخه پیاده‌سازی:** `feature/task-priority`  
> **اولویت درخواست تغییر:** بالا (`High`)  
> **وضعیت:** در حال بررسی و آماده تأیید عضو دوم / ادغام (`Under Review` → Pull Request)

---

## ۱. مشخصات درخواست تغییر

- **عنوان:** افزودن قابلیت تعیین اولویت وظایف (`Task Priority`)
- **شرح:** پشتیبانی کامل از سطوح اولویت **`Low`**، **`Medium`** (پیش‌فرض) و **`High`** در زمان ثبت، ویرایش، نمایش فهرست و ذخیره‌سازی در SQLite، همراه با مهاجرت خودکار و بدون از دست رفتن داده‌های نسخه خط مبنا (`v1.0.0`).
- **دلیل و ضرورت:** امکان تفکیک وظایف مهم/فوری از وظایف عادی برای کاربر و اجرای مستند فرایند مدیریت تغییر، کنترل نسخه و مهاجرت پایگاه‌داده در فاز سوم.
- **معیارهای پذیرش (`Acceptance Criteria`):**
  1. هر وظیفه دارای یکی از سه سطح `Low`، `Medium` یا `High` باشد و مقادیر خارج از این مجموعه رد شوند.
  2. اولویت پیش‌فرض وظایف جدید `Medium` باشد.
  3. هنگام ثبت وظیفه جدید امکان انتخاب اولویت وجود داشته باشد.
  4. هنگام ویرایش وظیفه امکان تغییر اولویت وجود داشته باشد.
  5. اولویت هر وظیفه در فهرست وظایف نمایش داده شود.
  6. اولویت وظایف در پایگاه‌داده SQLite ذخیره و پس از اجرای مجدد حفظ شود.
  7. پس از ارتقا از `v1.0.0` به `v1.1.0`، وظایف قبلی حفظ شوند و اولویت آن‌ها به‌صورت پیش‌فرض `Medium` در نظر گرفته شود.

---

## ۲. تحلیل و ارزیابی تأثیر تغییر (`Change Impact Analysis`)

### الف) تأثیر بر نیازمندی‌ها و قابلیت‌های موجود
تمام قابلیت‌های فاز اول و دوم بدون اختلال حفظ می‌شوند. سازگاری عقب‌رو (`Backward Compatibility`) با پیش‌فرض `Medium` در `POST` و اختیاری بودن `priority` در `PUT` تضمین شده است.

### ب) تأثیر بر ماژول‌ها، کلاس‌ها و فایل‌های کد منبع

| فایل | لایه | تغییر انجام‌شده |
| :--- | :--- | :--- |
| `app/domain/entities.py` | Domain | افزودن `VALID_PRIORITIES`، `DEFAULT_PRIORITY`، فیلد `priority`، متد `_validate_priority` و به‌روزرسانی `update_details`. |
| `app/domain/interfaces.py` | Domain | به‌روزرسانی امضای `ITaskService.create_task` و `ITaskService.update_task`. |
| `app/infrastructure/models.py` | Infrastructure | افزودن ستون `priority` (`VARCHAR(20) NOT NULL DEFAULT 'Medium'`) به `TaskModel` و به‌روزرسانی `__repr__`. |
| `app/infrastructure/database.py` | Infrastructure | افزودن تابع مهاجرت خودکار و تکرارپذیر `run_migrations(target_engine=None)`. |
| `app/infrastructure/sqlite_repository.py` | Infrastructure | نگاشت `priority` در `create`، `update` و `_to_entity`. |
| `app/services/task_service.py` | Service | انتقال پارامتر `priority` در `create_task` و `update_task`. |
| `app/schemas/task_schema.py` | Schemas | اعتبارسنجی Pydantic برای `priority` در `TaskCreateSchema`، `TaskUpdateSchema` و خروجی `TaskResponseSchema`. |
| `app/api/task_router.py` | API | ارسال `task_in.priority` در اندپوینت‌های `POST` و `PUT` و به‌روزرسانی مستندات Swagger. |
| `app/main.py` | App Entry | فراخوانی `run_migrations(engine)` در `lifespan` و ارتقای نسخه برنامه به `1.1.0`. |

### ج) تأثیر بر رابط کاربری (`UI/UX`)
- **`app/static/index.html`:** افزودن `<fieldset>` و `<legend>` با ۳ گزینه رادیویی دسترس‌پذیر (`Low`، `Medium` پیش‌فرض و `High`) در فرم ثبت وظیفه و به‌روزرسانی نشان نسخه به `۱.۱.۰`.
- **`app/static/css/style.css`:** افزودن استایل‌های واکنش‌گرا، فوکوس صفحه‌کلید (`:focus-visible`)، رنگ+آیکون+متن متمایز و پشتیبانی `forced-colors` برای انتخاب‌گر اولویت و نشان‌های کارت وظیفه.
- **`app/static/js/app.js`:** افزودن انتخاب اولویت در ویرایش درجا (`openInlineEdit`)، ارسال `priority` در `POST`/`PUT` و رندر نشان اولویت روی هر کارت به‌صورت ایمن با `createElement` و `textContent`.

### د) تأثیر بر ساختار پایگاه‌داده و مهاجرت داده‌ها
تابع `run_migrations` در لحظه راه‌اندازی سرور با `sqlalchemy.inspect` ستون‌های جدول `tasks` را بررسی می‌کند. در صورت نبود ستون `priority`، دستور `ALTER TABLE tasks ADD COLUMN priority VARCHAR(20) NOT NULL DEFAULT 'Medium'` در تراکنش امن اجرا شده و ردیف‌های قبلی با مقدار `'Medium'` حفظ می‌شوند. در اجراهای بعدی، تابع هیچ تغییری روی جدول ایجاد نمی‌کند (`Idempotent`).

### هـ) تأثیر بر آزمون‌ها، مستندات و تخمین تلاش
- **تأثیر بر آزمون‌ها:** افزودن ۵ آزمون جدید (مجموع: **۲۵ آزمون خودکار**) شامل ۲ آزمون اجباری فاز سوم، آزمون اعتبارسنجی، آزمون مهاجرت داده‌های `v1.0.0` و آزمون HTML صفحه اصلی.
- **تأثیر بر مستندات:** افزودن `docs/phase-3/` و به‌روزرسانی `README.md`.
- **تخمین تلاش تقریبی:** ۵ ساعت نفر (بک‌اند و مهاجرت ۱.۵ ساعت، رابط کاربری ۱.۵ ساعت، آزمون‌ها ۱ ساعت، مستندسازی و فرایند Git/PR یک ساعت).

### و) ریسک‌ها و راهکارهای کاهش ریسک

| ریسک | احتمال / شدت | راهکار کاهش ریسک |
| :--- | :---: | :--- |
| از دست رفتن داده‌های قدیمی در مهاجرت `todo.db` | متوسط / بالا | استفاده از `ALTER TABLE ADD COLUMN ... DEFAULT 'Medium'` همراه با تست روی فایل SQLite واقعی `v1.0.0`. |
| ناسازگاری با کلاینت‌ها/تست‌های فاز دوم | متوسط / متوسط | پیش‌فرض `Medium` در ایجاد و حفظ اولویت فعلی در ویرایش بدون فیلد `priority`. |
| آسیب‌پذیری DOM XSS در رابط کاربری جدید | کم / بالا | عدم استفاده از `.innerHTML` غیرخالی و بررسی خودکار در `test_frontend_xss_safety_and_security_headers`. |
| ورود مقادیر نامعتبر اولویت | متوسط / متوسط | اعتبارسنجی دوطرفه در Pydantic Schema و `TaskEntity` با کد خطای `422` و `ValueError`. |
| تداخل ادغام (`Merge Conflict`) | کم / متوسط | ایزوله‌سازی تغییر در شاخه `feature/task-priority` و بازبینی کد پیش از ادغام. |

---

## ۳. سوابق بررسی و تأیید درخواست تغییر

- **عضو اول — رضا صفری (`@Esnoby`):** تأییدشده در `Issue #1` (کامنت ثبت‌شده روی مخزن GitHub).
- **عضو دوم — امیرحسین میرزایی:** جهت ثبت تأیید نهایی روی `Issue #1` و بازبینی `Pull Request`.
