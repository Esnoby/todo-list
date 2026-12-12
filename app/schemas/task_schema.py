# ۰. فراخوانی ابزارهای اعتبارسنجی Pydantic، تایپ‌ها و ثابت‌های دامنه {#2ecc71, 6}
# ==========================================
from datetime import datetime, timezone
from typing import Optional
from pydantic import BaseModel, Field, field_validator, field_serializer, ConfigDict
from app.domain.entities import TITLE_MIN_LENGTH, TITLE_MAX_LENGTH, DESCRIPTION_MAX_LENGTH
# ==========================================

# ۱. اسکیمای اعتبارسنجی ورودی ایجاد و ویرایش وظیفه (Input Validation) {#9b59b6, 57}
# ==========================================
class TaskCreateSchema(BaseModel):
    """
    اسکیمای اعتبارسنجی ورودی جهت ایجاد وظیفه جدید
    جلوگیری از ثبت وظیفه با عنوان خالی/نامعتبر، نقض محدودیت طول کاراکترها و توضیحات اسپیس خالی
    """
    # ۱.۱. فیلدهای ورودی و اعتبارسنجی عنوان {#f1c40f, 24}
    title: str = Field(
        ...,
        description=f"عنوان وظیفه (الزامی، حداقل {TITLE_MIN_LENGTH} و حداکثر {TITLE_MAX_LENGTH} کاراکتر)"
    )
    description: Optional[str] = Field(
        default=None,
        description=f"توضیحات اختیاری وظیفه (حداکثر {DESCRIPTION_MAX_LENGTH} کاراکتر؛ اسپیس خالی غیرمجاز)"
    )

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, v: str) -> str:
        # بررسی نوع داده و مسدودسازی عنوان خالی یا صرفاً فاصله پیش از ارزیابی طول
        if not isinstance(v, str):
            raise ValueError("عنوان وظیفه باید از نوع رشته متنی باشد.")
        if not v or not v.strip():
            raise ValueError("عنوان وظیفه نمی‌تواند خالی یا شامل صرفاً کاراکترهای فاصله باشد.")
        cleaned = v.strip()
        if len(cleaned) < TITLE_MIN_LENGTH:
            raise ValueError(f"عنوان وظیفه باید حداقل {TITLE_MIN_LENGTH} کاراکتر باشد.")
        if len(cleaned) > TITLE_MAX_LENGTH:
            raise ValueError(f"عنوان وظیفه نمی‌تواند بیش از {TITLE_MAX_LENGTH} کاراکتر باشد.")
        return cleaned

    # ۱.۲. اعتبارسنجی توضیحات و اسکیمای ویرایش وظیفه {#1abc9c, 24}
    @field_validator("description", mode="before")
    @classmethod
    def validate_description(cls, v: Optional[str]) -> Optional[str]:
        # تفکیک فیلد اختیاری خالی از ورودی اسپیس خالی و اعمال محدودیت حداکثر طول
        if v is None:
            return None
        if not isinstance(v, str):
            raise ValueError("توضیحات وظیفه باید از نوع رشته متنی باشد.")
        if v == "":
            return None
        if not v.strip():
            raise ValueError("توضیحات وظیفه نمی‌تواند شامل صرفاً کاراکترهای فاصله (اسپیس) باشد.")
        cleaned = v.strip()
        if len(cleaned) > DESCRIPTION_MAX_LENGTH:
            raise ValueError(f"توضیحات وظیفه نمی‌تواند بیش از {DESCRIPTION_MAX_LENGTH} کاراکتر باشد.")
        return cleaned


class TaskUpdateSchema(TaskCreateSchema):
    """
    اسکیمای اعتبارسنجی ورودی جهت ویرایش عنوان و توضیحات وظیفه در اسپرینت دوم
    با بهره‌گیری از قوانین اعتبارسنجی یکسان برای عنوان و توضیحات
    """
    pass
# ==========================================

# ۲. اسکیمای ساختار خروجی وظیفه و پیام حذف برای ارسال به کلاینت {#3498db, 28}
# ==========================================
class TaskResponseSchema(BaseModel):
    """
    اسکیمای خروجی وظیفه برای ارسال به کلاینت با برچسب زمانی استاندارد UTC
    """
    id: int
    title: str
    description: Optional[str] = None
    status: str
    created_at: datetime

    @field_serializer("created_at")
    def serialize_created_at(self, dt: datetime) -> str:
        # افزودن پسوند صریح Z برای جلوگیری از تفسیر اشتباه ساعت به عنوان زمان محلی در مرورگر
        utc_dt = dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
        return utc_dt.isoformat().replace("+00:00", "Z")

    # پشتیبانی از تبدیل مستقیم شیء دامنه به JSON: فعال‌سازی خواندن ویژگی‌های شیء
    model_config = ConfigDict(from_attributes=True)


class TaskDeleteResponseSchema(BaseModel):
    """
    اسکیمای پاسخ تایید حذف وظیفه
    """
    id: int
    message: str
# ==========================================
