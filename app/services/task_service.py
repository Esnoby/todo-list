# ۰. فراخوانی موجودیت وظیفه، خطای عدم وجود و قراردادهای لایه {#2ecc71, 8}
# ==========================================
# ابزار تعریف نوع فهرست و مقادیر اختیاری
from typing import List, Optional
# فراخوانی مدل وظیفه، اولویت پیش‌فرض و خطای پیدا نشدن وظیفه از هسته برنامه
from app.domain.entities import TaskEntity, TaskNotFoundError, DEFAULT_PRIORITY
# فراخوانی قراردادهای مخزن داده و سرویس منطق برنامه
from app.domain.interfaces import ITaskRepository, ITaskService
# ==========================================

# ۱. پیاده‌سازی لایه منطق تجاری و هماهنگی عملیات‌های وظایف {#1abc9c, 76}
# ==========================================
class TaskService(ITaskService):
    """
    لایه میانی منطق برنامه که قوانین را اعمال کرده و دستورات را به مخزن داده تحویل می‌دهد
    """

    def __init__(self, repository: ITaskRepository):
        # دریافت مخزن داده از طریق قرارداد انتزاعی بدون وابستگی به نوع پایگاه‌داده
        self._repository = repository

    def create_task(
        self,
        title: str,
        description: Optional[str] = None,
        priority: str = DEFAULT_PRIORITY
    ) -> TaskEntity:
        """ساخت یک وظیفه جدید با وضعیت انجام‌نشده و اولویت مشخص‌شده یا پیش‌فرض متوسط"""
        # ساخت شیء وظیفه که به صورت خودکار قوانین طول، فاصله و اولویت را بررسی می‌کند
        task_entity = TaskEntity(
            id=None,
            title=title,
            description=description,
            status="انجام‌نشده",
            priority=priority
        )
        # تحویل شیء معتبر به مخزن برای ذخیره دائمی در پایگاه‌داده
        return self._repository.create(task_entity)

    def list_tasks(self) -> List[TaskEntity]:
        """دریافت فهرست تمام وظایف ثبت‌شده از مخزن داده"""
        return self._repository.get_all()

    def update_task(
        self,
        task_id: int,
        title: str,
        description: Optional[str] = None,
        priority: Optional[str] = None
    ) -> TaskEntity:
        """بررسی وجود وظیفه، اعتبارسنجی مقادیر جدید شامل اولویت و ذخیره ویرایش"""
        # جستجوی وظیفه در پایگاه‌داده با شماره یکتا
        existing_task = self._repository.get_by_id(task_id)
        # اگر وظیفه‌ای با این شماره نبود خطای پیدا نشدن وظیفه پرتاب می‌شود
        if not existing_task:
            raise TaskNotFoundError(f"وظیفه‌ای با شناسه #{task_id} یافت نشد.")

        # اجرای متد ویرایش روی موجودیت که عنوان، توضیحات و اولویت را اعتبارسنجی می‌کند
        existing_task.update_details(title=title, description=description, priority=priority)
        # ذخیره تغییرات جدید در پایگاه‌داده
        updated_task = self._repository.update(existing_task)
        if not updated_task:
            raise TaskNotFoundError(f"وظیفه‌ای با شناسه #{task_id} یافت نشد.")
        return updated_task

    def toggle_task_status(self, task_id: int) -> TaskEntity:
        """تغییر وضعیت انجام کار به حالت برعکس و ذخیره در پایگاه‌داده"""
        # اطمینان از وجود داشتن وظیفه پیش از تغییر وضعیت آن
        existing_task = self._repository.get_by_id(task_id)
        if not existing_task:
            raise TaskNotFoundError(f"وظیفه‌ای با شناسه #{task_id} یافت نشد.")

        # جابه‌جایی وضعیت بین انجام‌نشده و انجام‌شده
        existing_task.toggle_status()
        # ثبت وضعیت جدید در پایگاه‌داده
        updated_task = self._repository.update(existing_task)
        if not updated_task:
            raise TaskNotFoundError(f"وظیفه‌ای با شناسه #{task_id} یافت نشد.")
        return updated_task

    def delete_task(self, task_id: int) -> None:
        """حذف وظیفه از سیستم یا اعلام خطا در صورت وجود نداشتن شناسه"""
        # ارسال درخواست حذف به مخزن و بررسی نتیجه موفق یا ناموفق بودن آن
        deleted = self._repository.delete(task_id)
        if not deleted:
            raise TaskNotFoundError(f"وظیفه‌ای با شناسه #{task_id} یافت نشد.")
# ==========================================
