# ۰. فراخوانی کتابخانه‌های استاندارد و تایپ‌ها {#2ecc71, 5}
# ==========================================
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
# ==========================================

# ۱. تعریف خطای دامنه برای عدم وجود وظیفه {#e74c3c, 7}
# ==========================================
class TaskNotFoundError(LookupError):
    """
    خطای دامنه برای زمانی که وظیفه مورد نظر با شناسه درخواستی در سیستم وجود ندارد
    """
    pass
# ==========================================

# ۲. تعریف موجودیت دامنه وظیفه، قوانین اعتبارسنجی و متدهای رفتاری {#3498db, 52}
# ==========================================
VALID_STATUSES = ("انجام‌نشده", "انجام‌شده")


@dataclass
class TaskEntity:
    """
    موجودیت دامنه وظیفه (Domain Entity)
    مستقل از هرگونه فریم‌ورک یا دیتابیس خارجی مطابق با اصول معماری تمیز و طراحی شی‌گرا
    """
    id: Optional[int]
    title: str
    description: Optional[str] = None
    status: str = "انجام‌نشده"
    created_at: Optional[datetime] = None

    def __post_init__(self):
        # جلوگیری از ثبت داده نامعتبر در هسته دامنه: بررسی خالی نبودن و حذف فواصل اضافی عنوان
        self.title = self._validate_and_clean_title(self.title)
        self.description = self._clean_description(self.description)
        # جلوگیری از ثبت وضعیت غیرمجاز: بررسی تعلق وضعیت به مقادیر مجاز دامنه
        if self.status not in VALID_STATUSES:
            raise ValueError(f"وضعیت وظیفه نامعتبر است. مقادیر مجاز: {VALID_STATUSES}")
        # تضمین وجود زمان ایجاد: مقداردهی خودکار با زمان فعلی در صورت عدم ارسال
        if not self.created_at:
            self.created_at = datetime.utcnow()

    def update_details(self, title: str, description: Optional[str] = None) -> None:
        """ویرایش عنوان و توضیحات وظیفه همراه با اعتبارسنجی مجدد عنوان جدید"""
        # اعتبارسنجی عنوان جدید پیش از اعمال تغییر: تضمین حفظ سلامت موجودیت در هنگام ویرایش
        self.title = self._validate_and_clean_title(title)
        self.description = self._clean_description(description)

    def toggle_status(self) -> str:
        """تغییر وضعیت وظیفه از «انجام‌نشده» به «انجام‌شده» و بالعکس"""
        # تغییر چرخشی وضعیت انجام کار: پشتیبانی از بازگردانی وضعیت وظیفه در اسپرینت دوم
        self.status = "انجام‌شده" if self.status == "انجام‌نشده" else "انجام‌نشده"
        return self.status

    @staticmethod
    def _validate_and_clean_title(raw_title: str) -> str:
        if not raw_title or not raw_title.strip():
            raise ValueError("عنوان وظیفه نمی‌تواند خالی یا صرفاً فاصله باشد.")
        return raw_title.strip()

    @staticmethod
    def _clean_description(raw_desc: Optional[str]) -> Optional[str]:
        if raw_desc is not None:
            cleaned = raw_desc.strip()
            return cleaned if cleaned else None
        return None
# ==========================================
