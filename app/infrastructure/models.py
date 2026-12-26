# ۰. فراخوانی ستون‌های پایگاه‌داده، کلاس پایه و سقف طول حروف {#2ecc71, 9}
# ==========================================
# ابزارهای ثبت زمان و منطقه زمانی استاندارد
from datetime import datetime, timezone
# تعریف انواع ستون‌های عددی، متنی و زمانی در جدول پایگاه‌داده
from sqlalchemy import Column, Integer, String, DateTime
# استفاده از ثابت‌های طول و اولویت پیش‌فرض تعریف‌شده در لایه هسته برنامه
from app.domain.entities import TITLE_MAX_LENGTH, DESCRIPTION_MAX_LENGTH, DEFAULT_PRIORITY
from app.infrastructure.database import Base
# ==========================================

# ۱. تعریف ساختار جدول وظایف در پایگاه‌داده {#e67e22, 33}
# ==========================================
class TaskModel(Base):
    """
    توصیف ستون‌های جدول وظایف که داده‌ها درون آن روی دیسک ذخیره می‌شوند
    """
    # نام جدول داخل فایل پایگاه‌داده محلی
    __tablename__ = "tasks"

    # ستون شماره یکتای وظیفه که با هر ثبت خودکار یک عدد بالا می‌رود
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    # ستون عنوان با محدودیت طول و اجبار به داشتن مقدار غیرخالی
    title = Column(String(TITLE_MAX_LENGTH), nullable=False, index=True)
    # ستون توضیحات اختیاری که می‌تواند خالی باشد
    description = Column(String(DESCRIPTION_MAX_LENGTH), nullable=True)
    # ستون وضعیت انجام کار با مقدار اولیه انجام‌نشده
    status = Column(String(50), nullable=False, default="انجام‌نشده")
    # ستون سطح اولویت وظیفه با مقدار پیش‌فرض متوسط برای سازگاری با نسخه‌های قبلی
    priority = Column(
        String(20),
        nullable=False,
        default=DEFAULT_PRIORITY,
        server_default=DEFAULT_PRIORITY
    )
    # ستون تاریخ و ساعت ایجاد رکورد بر مبنای ساعت جهانی استاندارد
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    def __repr__(self) -> str:
        # نمایش خلاصه و خوانای اطلاعات ردیف هنگام بررسی و خطایابی برنامه
        return (
            f"<TaskModel(id={self.id}, title='{self.title}', "
            f"status='{self.status}', priority='{self.priority}')>"
        )
# ==========================================
