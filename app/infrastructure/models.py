# ۰. فراخوانی انواع ستون‌های SQLAlchemy، کلاس پایه و ثابت‌های طول {#2ecc71, 6}
# ==========================================
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime
from app.domain.entities import TITLE_MAX_LENGTH, DESCRIPTION_MAX_LENGTH
from app.infrastructure.database import Base
# ==========================================

# ۱. تعریف مدل جدول وظایف در لایه زیرساخت (ORM Model) {#e67e22, 20}
# ==========================================
class TaskModel(Base):
    """
    مدل جدول وظایف در پایگاه داده (SQLAlchemy ORM Model)
    مربوط به لایه زیرساخت (Infrastructure Layer)
    """
    __tablename__ = "tasks"

    # افزایش سرعت جستجو و یکتاسازی رکوردها: تعریف کلید اصلی خودافزا همراه با ایندکس
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    # جلوگیری از درج عنوان تهی و اعمال سقف طول در سطح دیتابیس
    title = Column(String(TITLE_MAX_LENGTH), nullable=False, index=True)
    description = Column(String(DESCRIPTION_MAX_LENGTH), nullable=True)
    status = Column(String(50), nullable=False, default="انجام‌نشده")
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    def __repr__(self) -> str:
        # تسهیل دیباگ و لاگ‌گیری: نمایش خلاصه مشخصات رکورد به صورت رشته خوانا
        return f"<TaskModel(id={self.id}, title='{self.title}', status='{self.status}')>"
# ==========================================
