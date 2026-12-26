# ۰. فراخوانی ابزارهای اعتبارسنجی ورودی، تاریخ و ثابت‌های طول {#2ecc71, 16}
# ==========================================
# ابزارهای کار با تاریخ و منطقه زمانی جهانی
from datetime import datetime, timezone
# ابزار تعریف فیلد اختیاری
from typing import Optional
# ابزارهای ساخت قالب ورودی و خروجی همراه با قوانین بررسی خودکار داده‌ها
from pydantic import BaseModel, Field, field_validator, field_serializer, ConfigDict
# فراخوانی حداقل و حداکثر طول مجاز و سطوح اولویت از لایه هسته برنامه
from app.domain.entities import (
    TITLE_MIN_LENGTH,
    TITLE_MAX_LENGTH,
    DESCRIPTION_MAX_LENGTH,
    VALID_PRIORITIES,
    DEFAULT_PRIORITY,
)
# ==========================================

# ۱. قالب اعتبارسنجی داده‌های ورودی هنگام ایجاد و ویرایش وظیفه {#9b59b6, 101}
# ==========================================
class TaskCreateSchema(BaseModel):
    """
    قالب بررسی داده‌های ارسالی از سمت کاربر هنگام ثبت یک وظیفه جدید
    """
    # فیلد عنوان که اجباری است و نباید از حداقل کمتر یا از حداکثر بیشتر باشد
    title: str = Field(
        ...,
        description=f"عنوان وظیفه (الزامی، حداقل {TITLE_MIN_LENGTH} و حداکثر {TITLE_MAX_LENGTH} کاراکتر)"
    )
    # فیلد توضیحات که اختیاری است ولی در صورت پر شدن نباید بیش از سقف مجاز یا فقط فاصله باشد
    description: Optional[str] = Field(
        default=None,
        description=f"توضیحات اختیاری وظیفه (حداکثر {DESCRIPTION_MAX_LENGTH} کاراکتر؛ اسپیس خالی غیرمجاز)"
    )
    # فیلد سطح اولویت وظیفه که هنگام عدم ارسال به صورت پیش‌فرض متوسط قرار می‌گیرد
    priority: str = Field(
        default=DEFAULT_PRIORITY,
        description="اولویت وظیفه: Low، Medium یا High (پیش‌فرض: Medium)"
    )

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, v: str) -> str:
        # اطمینان از اینکه مقدار فرستاده‌شده حتماً از جنس رشته متنی باشد
        if not isinstance(v, str):
            raise ValueError("عنوان وظیفه باید از نوع رشته متنی باشد.")
        # جلوگیری از ثبت عنوان کاملاً خالی یا متشکل از فاصله‌های سفید
        if not v or not v.strip():
            raise ValueError("عنوان وظیفه نمی‌تواند خالی یا شامل صرفاً کاراکترهای فاصله باشد.")
        # پاک کردن فاصله‌های اضافه ابتدا و انتهای متن پیش از شمارش حروف
        cleaned = v.strip()
        # بررسی حداقل طول عنوان پس از حذف فاصله‌های اضافه
        if len(cleaned) < TITLE_MIN_LENGTH:
            raise ValueError(f"عنوان وظیفه باید حداقل {TITLE_MIN_LENGTH} کاراکتر باشد.")
        # بررسی حداکثر طول عنوان پس از حذف فاصله‌های اضافه
        if len(cleaned) > TITLE_MAX_LENGTH:
            raise ValueError(f"عنوان وظیفه نمی‌تواند بیش از {TITLE_MAX_LENGTH} کاراکتر باشد.")
        return cleaned

    @field_validator("description", mode="before")
    @classmethod
    def validate_description(cls, v: Optional[str]) -> Optional[str]:
        # اگر فیلد توضیحات فرستاده نشده باشد، مقدار خالی مجاز برمی‌گردد
        if v is None:
            return None
        # بررسی متنی بودن نوع ورودی توضیحات
        if not isinstance(v, str):
            raise ValueError("توضیحات وظیفه باید از نوع رشته متنی باشد.")
        # اگر کادر اختیاری کاملاً خالی باشد، بدون توضیح ذخیره می‌شود
        if v == "":
            return None
        # اگر کاربر فقط فاصله خالی در توضیحات فرستاده باشد به عنوان ورودی نامعتبر رد می‌شود
        if not v.strip():
            raise ValueError("توضیحات وظیفه نمی‌تواند شامل صرفاً کاراکترهای فاصله (اسپیس) باشد.")
        # حذف فاصله‌های ابتدا و انتهای متن و بررسی سقف پانصد کاراکتر
        cleaned = v.strip()
        if len(cleaned) > DESCRIPTION_MAX_LENGTH:
            raise ValueError(f"توضیحات وظیفه نمی‌تواند بیش از {DESCRIPTION_MAX_LENGTH} کاراکتر باشد.")
        return cleaned

    @field_validator("priority", mode="before")
    @classmethod
    def validate_priority(cls, v: Optional[str]) -> str:
        # در زمان ثبت جدید، اگر فیلد اولویت ارسال نشود یا خالی باشد مقدار متوسط انتخاب می‌شود
        if v is None or v == "":
            return DEFAULT_PRIORITY
        # جلوگیری از پذیرش مقادیر غیرمتنی برای سطح اولویت
        if not isinstance(v, str):
            raise ValueError("اولویت وظیفه نامعتبر است. مقادیر مجاز: Low، Medium یا High.")
        # حذف فاصله‌های احتمالی و بررسی عضویت در سه سطح مجاز اولویت
        cleaned = v.strip()
        if cleaned not in VALID_PRIORITIES:
            raise ValueError("اولویت وظیفه نامعتبر است. مقادیر مجاز: Low، Medium یا High.")
        return cleaned


class TaskUpdateSchema(TaskCreateSchema):
    """
    قالب بررسی داده‌های ورودی هنگام ویرایش وظیفه که از قوانین ثبت جدید پیروی می‌کند
    و در صورت ارسال نشدن اولویت، اولویت قبلی وظیفه را بدون تغییر حفظ می‌نماید
    """
    priority: Optional[str] = Field(
        default=None,
        description="اولویت جدید وظیفه (اختیاری در ویرایش): Low، Medium یا High"
    )

    @field_validator("priority", mode="before")
    @classmethod
    def validate_priority(cls, v: Optional[str]) -> Optional[str]:
        # اگر در درخواست ویرایش فیلد اولویت اصلاً فرستاده نشود مقدار قبلی حفظ خواهد شد
        if v is None:
            return None
        # رد کردن رشته غیرمتنی یا مقدار نامعتبر خارج از سه سطح مجاز با کد خطای اعتبارسنجی
        if not isinstance(v, str):
            raise ValueError("اولویت وظیفه نامعتبر است. مقادیر مجاز: Low، Medium یا High.")
        cleaned = v.strip()
        if cleaned not in VALID_PRIORITIES:
            raise ValueError("اولویت وظیفه نامعتبر است. مقادیر مجاز: Low، Medium یا High.")
        return cleaned
# ==========================================

# ۲. قالب داده‌های خروجی وظیفه و پیام تایید حذف برای مرورگر {#3498db, 29}
# ==========================================
class TaskResponseSchema(BaseModel):
    """
    ساختار داده‌ای که سرور برای نمایش یک وظیفه به مرورگر برمی‌گرداند
    """
    id: int
    title: str
    description: Optional[str] = None
    status: str
    priority: str = DEFAULT_PRIORITY
    created_at: datetime

    @field_serializer("created_at")
    def serialize_created_at(self, dt: datetime) -> str:
        # تبدیل زمان به فرمت استاندارد جهانی همراه با علامت منطقه زمانی تا مرورگر ساعت را دقیق نشان دهد
        utc_dt = dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
        return utc_dt.isoformat().replace("+00:00", "Z")

    # فعال کردن تبدیل خودکار ویژگی‌های شیء دامنه به قالب خروجی سرور
    model_config = ConfigDict(from_attributes=True)


class TaskDeleteResponseSchema(BaseModel):
    """
    ساختار پیام تاییدی که پس از حذف موفق یک وظیفه به مرورگر ارسال می‌شود
    """
    id: int
    message: str
# ==========================================
