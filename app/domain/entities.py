# ۰. فراخوانی کتابخانه‌های استاندارد، تایپ‌ها و ثابت‌های محدودیت طول {#2ecc71, 9}
# ==========================================
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional

TITLE_MIN_LENGTH = 3
TITLE_MAX_LENGTH = 100
DESCRIPTION_MAX_LENGTH = 500
# ==========================================

# ۱. تعریف خطای دامنه برای عدم وجود وظیفه {#e74c3c, 7}
# ==========================================
class TaskNotFoundError(LookupError):
    """
    خطای دامنه برای زمانی که وظیفه مورد نظر با شناسه درخواستی در سیستم وجود ندارد
    """
    pass
# ==========================================

# ۲. تعریف موجودیت دامنه وظیفه، قوانین اعتبارسنجی و متدهای رفتاری {#3498db, 71}
# ==========================================
VALID_STATUSES = ("انجام‌نشده", "انجام‌شده")


@dataclass
class TaskEntity:
    """
    موجودیت دامنه وظیفه (Domain Entity)
    مستقل از هرگونه فریم‌ورک یا دیتابیس خارجی مطابق با اصول معماری تمیز و طراحی شی‌گرا
    """
    # ۲.۱. تعریف ویژگی‌های موجودیت و اعتبارسنجی اولیه ساخت {#f1c40f, 19}
    id: Optional[int]
    title: str
    description: Optional[str] = None
    status: str = "انجام‌نشده"
    created_at: Optional[datetime] = None

    def __post_init__(self):
        # جلوگیری از ثبت داده نامعتبر در هسته دامنه: بررسی خالی نبودن، حذف فواصل و محدودیت طول کاراکترها
        self.title = self._validate_and_clean_title(self.title)
        self.description = self._validate_and_clean_description(self.description)
        # جلوگیری از ثبت وضعیت غیرمجاز: بررسی تعلق وضعیت به مقادیر مجاز دامنه
        if self.status not in VALID_STATUSES:
            raise ValueError(f"وضعیت وظیفه نامعتبر است. مقادیر مجاز: {VALID_STATUSES}")
        # تضمین وجود زمان ایجاد استاندارد UTC با منطقه زمانی صریح برای تبدیل دقیق به ساعت محلی
        if not self.created_at:
            self.created_at = datetime.now(timezone.utc)
        elif self.created_at.tzinfo is None:
            self.created_at = self.created_at.replace(tzinfo=timezone.utc)

    # ۲.۲. متدهای رفتاری ویرایش جزئیات و تغییر وضعیت وظیفه {#1abc9c, 12}
    def update_details(self, title: str, description: Optional[str] = None) -> None:
        """ویرایش عنوان و توضیحات وظیفه همراه با اعتبارسنجی مجدد عنوان جدید و توضیحات"""
        # اعتبارسنجی عنوان و توضیحات جدید پیش از اعمال تغییر: تضمین حفظ سلامت موجودیت
        self.title = self._validate_and_clean_title(title)
        self.description = self._validate_and_clean_description(description)

    def toggle_status(self) -> str:
        """تغییر وضعیت وظیفه از «انجام‌نشده» به «انجام‌شده» و بالعکس"""
        # تغییر چرخشی وضعیت انجام کار: پشتیبانی از بازگردانی وضعیت وظیفه در اسپرینت دوم
        self.status = "انجام‌شده" if self.status == "انجام‌نشده" else "انجام‌نشده"
        return self.status

    # ۲.۳. متدهای داخلی اعتبارسنجی طول و پاک‌سازی متون {#9b59b6, 26}
    @staticmethod
    def _validate_and_clean_title(raw_title: str) -> str:
        if not isinstance(raw_title, str) or not raw_title.strip():
            raise ValueError("عنوان وظیفه نمی‌تواند خالی یا صرفاً فاصله باشد.")
        cleaned = raw_title.strip()
        if len(cleaned) < TITLE_MIN_LENGTH:
            raise ValueError(f"عنوان وظیفه باید حداقل {TITLE_MIN_LENGTH} کاراکتر باشد.")
        if len(cleaned) > TITLE_MAX_LENGTH:
            raise ValueError(f"عنوان وظیفه نمی‌تواند بیش از {TITLE_MAX_LENGTH} کاراکتر باشد.")
        return cleaned

    @staticmethod
    def _validate_and_clean_description(raw_desc: Optional[str]) -> Optional[str]:
        if raw_desc is None:
            return None
        if not isinstance(raw_desc, str):
            raise ValueError("توضیحات وظیفه باید از نوع متن باشد.")
        if raw_desc == "":
            return None
        # جلوگیری از پذیرش توضیحات به صورت اسپیس خالی: رد رشته‌های غیرتهی که فقط فاصله دارند
        if not raw_desc.strip():
            raise ValueError("توضیحات وظیفه نمی‌تواند صرفاً شامل کاراکترهای فاصله باشد.")
        cleaned = raw_desc.strip()
        if len(cleaned) > DESCRIPTION_MAX_LENGTH:
            raise ValueError(f"توضیحات وظیفه نمی‌تواند بیش از {DESCRIPTION_MAX_LENGTH} کاراکتر باشد.")
        return cleaned
# ==========================================
