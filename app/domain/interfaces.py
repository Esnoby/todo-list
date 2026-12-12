# ۰. فراخوانی ابزارهای کلاس انتزاعی و موجودیت دامنه {#2ecc71, 5}
# ==========================================
from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.entities import TaskEntity
# ==========================================

# ۱. تعریف قرارداد انتزاعی مخزن داده (Repository Interface) {#f1c40f, 39}
# ==========================================
class ITaskRepository(ABC):
    """
    اینترفیس مخزن داده (Repository Interface)
    طبق اصل وارونگی وابستگی (DIP) و اصل تفکیک اینترفیس (ISP)
    """

    # ۱.۱. متدهای ایجاد و واکشی وظایف از مخزن {#3498db, 18}
    @abstractmethod
    def create(self, task: TaskEntity) -> TaskEntity:
        """ذخیره‌سازی یک وظیفه جدید در پایگاه داده"""
        # اجبار کلاس‌های فرزند به پیاده‌سازی متد ثبت: تضمین قرارداد ذخیره‌سازی داده
        pass

    @abstractmethod
    def get_all(self) -> List[TaskEntity]:
        """بازیابی تمام وظایف ذخیره‌شده بر اساس جدیدترین زمان ایجاد"""
        # اجبار کلاس‌های فرزند به پیاده‌سازی متد واکشی لیست: یکسان‌سازی خروجی مخازن
        pass

    @abstractmethod
    def get_by_id(self, task_id: int) -> Optional[TaskEntity]:
        """بازیابی یک وظیفه بر اساس شناسه یکتا"""
        # اجبار کلاس‌های فرزند به پیاده‌سازی جستجو با شناسه: پشتیبانی از دسترسی مستقیم
        pass

    # ۱.۲. متدهای به‌روزرسانی و حذف در مخزن داده {#1abc9c, 11}
    @abstractmethod
    def update(self, task: TaskEntity) -> Optional[TaskEntity]:
        """به‌روزرسانی اطلاعات یا وضعیت یک وظیفه موجود در پایگاه داده"""
        # اجبار کلاس‌های فرزند به پیاده‌سازی متد ویرایش: تضمین ماندگاری تغییرات اسپرینت دوم
        pass

    @abstractmethod
    def delete(self, task_id: int) -> bool:
        """حذف یک وظیفه از پایگاه داده بر اساس شناسه یکتا"""
        # اجبار کلاس‌های فرزند به پیاده‌سازی متد حذف: برگرداندن نتیجه موفقیت یا عدم وجود رکورد
        pass
# ==========================================

# ۲. تعریف قرارداد انتزاعی سرویس بیزینس (Service Interface) {#9b59b6, 38}
# ==========================================
class ITaskService(ABC):
    """
    اینترفیس لایه سرویس بیزینس (Service Interface)
    """

    # ۲.۱. عملیات ایجاد و دریافت فهرست وظایف {#e67e22, 12}
    @abstractmethod
    def create_task(self, title: str, description: Optional[str] = None) -> TaskEntity:
        """اعتبارسنجی بیزینس و ثبت وظیفه جدید"""
        # جداسازی لایه کنترلر از پیاده‌سازی منطق تجاری: تعریف امضای استاندارد ایجاد وظیفه
        pass

    @abstractmethod
    def list_tasks(self) -> List[TaskEntity]:
        """دریافت لیست تمام وظایف موجود در سیستم"""
        # جداسازی لایه کنترلر از منطق بازیابی: تعریف امضای استاندارد دریافت فهرست وظایف
        pass

    # ۲.۲. عملیات ویرایش، تغییر وضعیت و حذف وظایف {#2ecc71, 17}
    @abstractmethod
    def update_task(self, task_id: int, title: str, description: Optional[str] = None) -> TaskEntity:
        """ویرایش عنوان و توضیحات یک وظیفه ثبت‌شده با بررسی وجود و اعتبار آن"""
        # جداسازی لایه کنترلر از منطق ویرایش: تعریف امضای استاندارد به‌روزرسانی وظیفه
        pass

    @abstractmethod
    def toggle_task_status(self, task_id: int) -> TaskEntity:
        """تغییر وضعیت وظیفه بین «انجام‌نشده» و «انجام‌شده»"""
        # جداسازی لایه کنترلر از منطق تغییر وضعیت: تعریف امضای استاندارد تغییر وضعیت وظیفه
        pass

    @abstractmethod
    def delete_task(self, task_id: int) -> None:
        """حذف یک وظیفه ثبت‌شده پس از بررسی وجود آن در سیستم"""
        # جداسازی لایه کنترلر از منطق حذف: تعریف امضای استاندارد حذف وظیفه
        pass
# ==========================================
