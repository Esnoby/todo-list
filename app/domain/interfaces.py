# ۰. فراخوانی ابزار تعریف قراردادهای انتزاعی و مدل وظیفه {#2ecc71, 8}
# ==========================================
# ابزار ساخت کلاس‌های پایه و قراردادهای اجباری در پایتون
from abc import ABC, abstractmethod
# ابزار تعریف فهرست و مقادیر اختیاری برای ورودی و خروجی توابع
from typing import List, Optional
# فراخوانی موجودیت اصلی وظیفه و اولویت پیش‌فرض از لایه دامنه
from app.domain.entities import TaskEntity, DEFAULT_PRIORITY
# ==========================================

# ۱. قرارداد انتزاعی بخش ذخیره‌سازی داده در پایگاه‌داده {#f1c40f, 37}
# ==========================================
class ITaskRepository(ABC):
    """
    این کلاس فقط چارچوب و فهرست کارهای لازم برای ارتباط با پایگاه‌داده را مشخص می‌کند
    تا بتوان نوع پایگاه‌داده را بدون تغییر کدهای اصلی برنامه عوض کرد
    """

    @abstractmethod
    def create(self, task: TaskEntity) -> TaskEntity:
        """ذخیره یک وظیفه جدید در پایگاه‌داده"""
        # هر کلاسی که از این قرارداد پیروی می‌کند باید روش ساخت را بنویسد
        pass

    @abstractmethod
    def get_all(self) -> List[TaskEntity]:
        """دریافت فهرست تمام وظایف ثبت‌شده از جدیدترین به قدیمی‌ترین"""
        # اجبار به پیاده‌سازی روش خواندن فهرست کامل وظایف
        pass

    @abstractmethod
    def get_by_id(self, task_id: int) -> Optional[TaskEntity]:
        """پیدا کردن یک وظیفه با کمک شماره یکتای آن"""
        # اجبار به پیاده‌سازی جستجوی تکی با شماره شناسه
        pass

    @abstractmethod
    def update(self, task: TaskEntity) -> Optional[TaskEntity]:
        """ذخیره تغییرات ویرایش یا تغییر وضعیت یک وظیفه موجود"""
        # اجبار به پیاده‌سازی روش به‌روزرسانی رکورد در پایگاه‌داده
        pass

    @abstractmethod
    def delete(self, task_id: int) -> bool:
        """حذف دائمی یک وظیفه با شماره شناسه از پایگاه‌داده"""
        # اجبار به پیاده‌سازی روش پاک کردن رکورد و برگرداندن نتیجه موفقیت
        pass
# ==========================================

# ۲. قرارداد انتزاعی لایه منطق تجاری و قوانین برنامه {#9b59b6, 47}
# ==========================================
class ITaskService(ABC):
    """
    چارچوب اصلی عملیات‌های منطقی سیستم که لایه وب فقط با همین قرارداد کار می‌کند
    """

    @abstractmethod
    def create_task(
        self,
        title: str,
        description: Optional[str] = None,
        priority: str = DEFAULT_PRIORITY
    ) -> TaskEntity:
        """بررسی قوانین و ثبت وظیفه جدید همراه با اولویت"""
        # تعریف شکل استاندارد ایجاد وظیفه بدون وابستگی به جزئیات پایگاه‌داده
        pass

    @abstractmethod
    def list_tasks(self) -> List[TaskEntity]:
        """دریافت فهرست تمام وظایف موجود"""
        # تعریف شکل استاندارد دریافت فهرست وظایف
        pass

    @abstractmethod
    def update_task(
        self,
        task_id: int,
        title: str,
        description: Optional[str] = None,
        priority: Optional[str] = None
    ) -> TaskEntity:
        """ویرایش عنوان، توضیحات و اولویت یک وظیفه پس از بررسی وجود آن"""
        # تعریف شکل استاندارد ویرایش وظیفه
        pass

    @abstractmethod
    def toggle_task_status(self, task_id: int) -> TaskEntity:
        """تغییر وضعیت وظیفه بین انجام‌نشده و انجام‌شده"""
        # تعریف شکل استاندارد تغییر وضعیت وظیفه
        pass

    @abstractmethod
    def delete_task(self, task_id: int) -> None:
        """حذف یک وظیفه ثبت‌شده پس از اطمینان از وجود آن"""
        # تعریف شکل استاندارد حذف وظیفه
        pass
# ==========================================
