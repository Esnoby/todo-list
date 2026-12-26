# ۰. فراخوانی ابزارهای هسته وب، پایگاه‌داده و مسیرهای برنامه {#2ecc71, 14}
# ==========================================
# ابزار کار با مسیر پوشه‌ها و فایل‌های سیستم‌عامل
import os
# ابزار مدیریت زمان شروع و پایان کار برنامه
from contextlib import asynccontextmanager
# ابزارهای اصلی ساخت سرور وب، دریافت درخواست و ارسال فایل صفحه
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
# فراخوانی تنظیمات پایگاه‌داده، موتور اتصال و تابع مهاجرت خودکار ساختار جدول‌ها
from app.infrastructure.database import Base, engine, run_migrations
# فراخوانی مسیرهای ثبت، مشاهده، ویرایش و حذف وظایف
from app.api.task_router import router as task_router
# ==========================================

# ۱. آماده‌سازی پایگاه‌داده در لحظه روشن شدن سرور {#1abc9c, 10}
# ==========================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    # ساخت خودکار جدول‌های پایگاه‌داده هنگام بالا آمدن سرور در صورت نبودن آن‌ها
    Base.metadata.create_all(bind=engine)
    # اجرای مهاجرت ایمن برای افزودن ستون اولویت به پایگاه‌داده‌های قدیمی بدون حذف داده‌ها
    run_migrations(engine)
    # دادن اجازه شروع کار به سرور تا زمان خاموش شدن برنامه
    yield
# ==========================================

# ۲. پیکربندی برنامه اصلی، امنیت پاسخ‌ها و نمایش صفحه وب {#3498db, 46}
# ==========================================
# ساخت نمونه اصلی برنامه وب همراه با عنوان، توضیحات، شماره نسخه و تابع راه‌اندازی
app = FastAPI(
    title="سامانه مدیریت وظایف (Todo App)",
    description="پروژه درس مهندسی نرم‌افزار - فاز اول، دوم و سوم",
    version="1.1.0",
    lifespan=lifespan
)


# لایه میانی که از تمام پاسخ‌های ارسالی سرور عبور می‌کند و هدر امنیتی اضافه می‌نماید
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    # ارسال درخواست به بخش اصلی برنامه و دریافت پاسخ آماده شده
    response = await call_next(request)
    # جلوگیری از حدس زدن اشتباه نوع فایل‌ها توسط مرورگر
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    # جلوگیری از نمایش سایت درون قاب یک سایت ناشناس دیگر
    response.headers.setdefault("X-Frame-Options", "DENY")
    # محدود کردن ارسال نشانی صفحه هنگام کلیک به سایت‌های بیرونی
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response


# وصل کردن تمام مسیرهای مدیریت وظایف به برنامه اصلی سرور
app.include_router(task_router)

# ساخت مسیر پوشه فایل‌های ظاهری صفحه وب در کنار همین فایل
static_dir = os.path.join(os.path.dirname(__file__), "static")
# اگر به هر دلیلی پوشه فایل‌های ظاهری وجود نداشت به صورت خودکار ساخته می‌شود
if not os.path.exists(static_dir):
    os.makedirs(static_dir, exist_ok=True)

# معرفی پوشه فایل‌های ایستا مثل استایل و اسکریپت به سرور وب
app.mount("/static", StaticFiles(directory=static_dir), name="static")


# تعریف نشانی اصلی سایت؛ وقتی کاربر وارد صفحه اول می‌شود این تابع اجرا می‌گردد
@app.get("/", include_in_schema=False)
async def serve_frontend():
    """ارسال صفحه اصلی رابط کاربری به مرورگر کاربر"""
    # پیدا کردن مسیر دقیق فایل صفحه اول در پوشه فایل‌های ظاهری
    index_path = os.path.join(static_dir, "index.html")
    # خواندن و ارسال فایل صفحه وب برای نمایش در مرورگر
    return FileResponse(index_path)
# ==========================================
