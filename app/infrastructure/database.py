# ۰. فراخوانی ابزارهای سیستم‌عامل و اتصال به پایگاه‌داده {#2ecc71, 7}
# ==========================================
# ابزار خواندن متغیرهای محیطی سیستم‌عامل
import os
# ابزارهای ساخت موتور اتصال، بازرسی ساختار جدول‌ها، اجرای دستور خام و نشست پایگاه‌داده
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker
# ==========================================

# ۱. پیکربندی موتور اتصال و ساختار پایه جدول‌های پایگاه‌داده {#3498db, 16}
# ==========================================
# خواندن نشانی پایگاه‌داده از تنظیمات محیطی یا ساخت فایل محلی در کنار پروژه
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./todo.db")

# ساخت موتور ارتباط با پایگاه‌داده همراه با تنظیم سازگاری برای درخواست‌های هم‌زمان وب
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# تعریف سازنده نشست‌های ارتباط با پایگاه‌داده برای کنترل دقیق ثبت تغییرات
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# کلاس مادر که تمام مدل‌های جدول پایگاه‌داده از آن ارث می‌برند
Base = declarative_base()
# ==========================================

# ۲. تابع تحویل و بستن ایمن نشست پایگاه‌داده برای هر درخواست {#1abc9c, 15}
# ==========================================
def get_db():
    """
    باز کردن یک ارتباط موقت با پایگاه‌داده برای هر درخواست کاربر
    و بستن قطعی آن بلافاصله پس از ارسال پاسخ
    """
    # باز کردن یک نشست تازه از پایگاه‌داده
    db = SessionLocal()
    try:
        # تحویل موقت ارتباط فعال به درخواست جاری تا کارش تمام شود
        yield db
    finally:
        # بستن حتمی ارتباط در پایان کار برای جلوگیری از اشغال حافظه یا قفل شدن فایل
        db.close()
# ==========================================

# ۳. مهاجرت خودکار و تکرارپذیر ساختار جدول وظایف برای حفظ داده‌های قبلی {#e67e22, 34}
# ==========================================
def run_migrations(target_engine=None) -> bool:
    """
    ارتقای خودکار ساختار جدول وظایف بدون حذف داده‌های ثبت‌شده در نسخه‌های قبلی
    و مقداردهی پیش‌فرض سطح متوسط برای ستون اولویت در وظایف قدیمی
    """
    # انتخاب موتور پایگاه‌داده ارسالی در آزمون یا موتور پیش‌فرض برنامه اصلی
    active_engine = target_engine or engine
    # ساخت بازرس ساختار پایگاه‌داده برای بررسی جدول‌ها و ستون‌های موجود
    inspector = inspect(active_engine)
    # اگر جدول وظایف هنوز ساخته نشده باشد نیازی به مهاجرت نیست
    if "tasks" not in inspector.get_table_names():
        return False

    # استخراج نام تمام ستون‌های فعلی جدول وظایف
    existing_columns = {col["name"] for col in inspector.get_columns("tasks")}
    if "priority" not in existing_columns:
        # افزودن ستون اولویت در یک تراکنش امن همراه با مقدار پیش‌فرض متوسط برای ردیف‌های قدیمی
        with active_engine.begin() as conn:
            conn.execute(
                text("ALTER TABLE tasks ADD COLUMN priority VARCHAR(20) NOT NULL DEFAULT 'Medium'")
            )
            conn.execute(
                text("UPDATE tasks SET priority = 'Medium' WHERE priority IS NULL OR TRIM(priority) = ''")
            )
        return True

    # بررسی احتیاطی برای تکمیل هر ردیف قدیمی که به هر دلیل اولویت خالی داشته باشد
    with active_engine.begin() as conn:
        conn.execute(
            text("UPDATE tasks SET priority = 'Medium' WHERE priority IS NULL OR TRIM(priority) = ''")
        )
    return False
# ==========================================
