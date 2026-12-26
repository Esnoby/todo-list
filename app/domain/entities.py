# ۰. فراخوانی ابزارهای پایه، تاریخ جهانی و محدودیت‌های طول {#2ecc71, 18}
# ==========================================
# ابزار ساده‌سازی ساخت کلاس‌های نگهداری داده
from dataclasses import dataclass
# ابزار کار با تاریخ، ساعت و منطقه زمانی استاندارد جهانی
from datetime import datetime, timezone
# ابزار مشخص کردن فیلدهایی که ممکن است مقدار خالی داشته باشند
from typing import Optional

# حداقل تعداد حروف مجاز برای عنوان هر وظیفه
TITLE_MIN_LENGTH = 3
# حداکثر تعداد حروف مجاز برای عنوان هر وظیفه
TITLE_MAX_LENGTH = 100
# حداکثر تعداد حروف مجاز برای توضیحات اختیاری وظیفه
DESCRIPTION_MAX_LENGTH = 500
# سه سطح اولویت مجاز در سیستم و مقدار پیش‌فرض هنگام ثبت وظیفه جدید
VALID_PRIORITIES = ("Low", "Medium", "High")
DEFAULT_PRIORITY = "Medium"
# ==========================================

# ۱. تعریف خطای اختصاصی برای زمانی که وظیفه‌ای پیدا نشود {#e74c3c, 7}
# ==========================================
class TaskNotFoundError(LookupError):
    """
    خطایی که وقتی کاربر سراغ شناسه ناموجود برود در لایه منطق برنامه پرتاب می‌شود
    """
    pass
# ==========================================

# ۲. تعریف موجودیت اصلی وظیفه و قوانین اعتبارسنجی هسته برنامه {#3498db, 107}
# ==========================================
# فهرست دو وضعیت مجاز برای هر وظیفه در کل سیستم
VALID_STATUSES = ("انجام‌نشده", "انجام‌شده")


@dataclass
class TaskEntity:
    """
    مدل خالص یک وظیفه در هسته برنامه که به هیچ پایگاه‌داده یا سرور خاصی وابسته نیست
    """
    # شماره یکتای وظیفه که پس از ذخیره در پایگاه‌داده مقدار می‌گیرد
    id: Optional[int]
    # متن اصلی و الزامی عنوان وظیفه
    title: str
    # توضیحات تکمیلی وظیفه که اختیاری است و می‌تواند مقدار نداشته باشد
    description: Optional[str] = None
    # وضعیت انجام کار که به طور پیش‌فرض روی «انجام‌نشده» قرار دارد
    status: str = "انجام‌نشده"
    # سطح اولویت انجام کار که به طور پیش‌فرض روی سطح متوسط قرار دارد
    priority: str = DEFAULT_PRIORITY
    # تاریخ و ساعت دقیق ثبت شدن وظیفه
    created_at: Optional[datetime] = None

    def __post_init__(self):
        # بلافاصله پس از ساخته شدن وظیفه، عنوان، توضیحات و اولویت آن بررسی و پاک‌سازی می‌شوند
        self.title = self._validate_and_clean_title(self.title)
        self.description = self._validate_and_clean_description(self.description)
        self.priority = self._validate_priority(self.priority)
        # جلوگیری از ثبت وضعیت ناشناخته خارج از دو مقدار مجاز بالا
        if self.status not in VALID_STATUSES:
            raise ValueError(f"وضعیت وظیفه نامعتبر است. مقادیر مجاز: {VALID_STATUSES}")
        # اگر زمان ثبت ارسال نشده بود، ساعت فعلی جهانی ذخیره می‌شود
        if not self.created_at:
            self.created_at = datetime.now(timezone.utc)
        # اگر ساعت خوانده‌شده از پایگاه‌داده برچسب منطقه زمانی نداشت، به آن اضافه می‌شود
        elif self.created_at.tzinfo is None:
            self.created_at = self.created_at.replace(tzinfo=timezone.utc)

    def update_details(
        self,
        title: str,
        description: Optional[str] = None,
        priority: Optional[str] = None
    ) -> None:
        """ویرایش عنوان، توضیحات و در صورت ارسال اولویت وظیفه همراه با بررسی قوانین"""
        # قبل از جایگزین کردن مقادیر جدید، تمام قوانین اعتبارسنجی دوباره اجرا می‌شوند
        self.title = self._validate_and_clean_title(title)
        self.description = self._validate_and_clean_description(description)
        # تنها در صورتی که اولویت جدید فرستاده شده باشد جایگزین و اعتبارسنجی می‌شود
        if priority is not None:
            self.priority = self._validate_priority(priority)

    def toggle_status(self) -> str:
        """تغییر چرخشی وضعیت وظیفه بین انجام‌نشده و انجام‌شده"""
        # اگر انجام‌نشده بود به انجام‌شده تغییر می‌کند و اگر انجام‌شده بود برمی‌گردد
        self.status = "انجام‌شده" if self.status == "انجام‌نشده" else "انجام‌نشده"
        return self.status

    @staticmethod
    def _validate_and_clean_title(raw_title: str) -> str:
        # بررسی متنی بودن و اطمینان از اینکه عنوان خالی یا صرفاً فاصله نباشد
        if not isinstance(raw_title, str) or not raw_title.strip():
            raise ValueError("عنوان وظیفه نمی‌تواند خالی یا صرفاً فاصله باشد.")
        # حذف فاصله‌های اضافی از ابتدا و انتهای عنوان
        cleaned = raw_title.strip()
        # بررسی رعایت حداقل تعداد حروف مجاز برای عنوان
        if len(cleaned) < TITLE_MIN_LENGTH:
            raise ValueError(f"عنوان وظیفه باید حداقل {TITLE_MIN_LENGTH} کاراکتر باشد.")
        # بررسی رعایت حداکثر تعداد حروف مجاز برای عنوان
        if len(cleaned) > TITLE_MAX_LENGTH:
            raise ValueError(f"عنوان وظیفه نمی‌تواند بیش از {TITLE_MAX_LENGTH} کاراکتر باشد.")
        return cleaned

    @staticmethod
    def _validate_and_clean_description(raw_desc: Optional[str]) -> Optional[str]:
        # اگر توضیحات اصلاً ارسال نشده بود، مقدار خالی معتبر برگردانده می‌شود
        if raw_desc is None:
            return None
        # اگر مقدار توضیحات از نوع متن نباشد خطا صادر می‌شود
        if not isinstance(raw_desc, str):
            raise ValueError("توضیحات وظیفه باید از نوع متن باشد.")
        # اگر کاربر فیلد اختیاری را کاملاً خالی رها کرده باشد، بدون توضیح ذخیره می‌شود
        if raw_desc == "":
            return None
        # اگر کاربر فقط فاصله خالی در توضیحات تایپ کرده باشد، به عنوان خطا رد می‌شود
        if not raw_desc.strip():
            raise ValueError("توضیحات وظیفه نمی‌تواند صرفاً شامل کاراکترهای فاصله باشد.")
        # حذف فاصله‌های ابتدا و انتهای توضیحات معتبر و بررسی سقف طول مجاز
        cleaned = raw_desc.strip()
        if len(cleaned) > DESCRIPTION_MAX_LENGTH:
            raise ValueError(f"توضیحات وظیفه نمی‌تواند بیش از {DESCRIPTION_MAX_LENGTH} کاراکتر باشد.")
        return cleaned

    @staticmethod
    def _validate_priority(raw_priority: Optional[str]) -> str:
        # اگر مقداری برای اولویت ارسال نشده بود، سطح متوسط به عنوان پیش‌فرض انتخاب می‌شود
        if raw_priority is None:
            return DEFAULT_PRIORITY
        # اطمینان از متنی بودن مقدار اولویت پیش از بررسی عضویت در فهرست مجاز
        if not isinstance(raw_priority, str):
            raise ValueError("اولویت وظیفه نامعتبر است. مقادیر مجاز: Low، Medium یا High.")
        # حذف فاصله‌های احتمالی ابتدا و انتها و بررسی معتبر بودن سطح اولویت
        cleaned = raw_priority.strip()
        if cleaned not in VALID_PRIORITIES:
            raise ValueError("اولویت وظیفه نامعتبر است. مقادیر مجاز: Low، Medium یا High.")
        return cleaned
# ==========================================
