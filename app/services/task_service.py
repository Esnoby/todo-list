# ۰. فراخوانی موجودیت دامنه، خطاها و اینترفیس‌های انتزاعی {#2ecc71, 5}
# ==========================================
from typing import List, Optional
from app.domain.entities import TaskEntity, TaskNotFoundError
from app.domain.interfaces import ITaskRepository, ITaskService
# ==========================================

# ۱. پیاده‌سازی لایه سرویس و قوانین تجاری مدیریت وظایف {#1abc9c, 76}
# ==========================================
class TaskService(ITaskService):
    """
    لایه سرویس بیزینس (Business Logic Service)
    این کلاس مسئول هماهنگی و منطق کار با وظایف است و صرفاً به اینترفیس انتزاعی ITaskRepository وابسته است (DIP).
    """

    # ۱.۱. تزریق وابستگی مخزن، ایجاد و مشاهده فهرست وظایف {#3498db, 26}
    def __init__(self, repository: ITaskRepository):
        # رعایت اصل وارونگی وابستگی (DIP): دریافت مخزن از طریق اینترفیس انتزاعی
        self._repository = repository

    def create_task(self, title: str, description: Optional[str] = None) -> TaskEntity:
        """
        ایجاد و اعتبارسنجی وظیفه جدید مطابق نیازمندی‌های اسپرینت اول:
        - وضعیت اولیه تمام وظایف الزاماً «انجام‌نشده» است.
        - عنوان باید غیرخالی و معتبر باشد.
        """
        # اعمال قوانین دامنه پیش از ذخیره‌سازی: ساخت موجودیت با وضعیت پیش‌فرض «انجام‌نشده»
        task_entity = TaskEntity(
            id=None,
            title=title,
            description=description,
            status="انجام‌نشده"
        )
        return self._repository.create(task_entity)

    def list_tasks(self) -> List[TaskEntity]:
        """
        بازیابی فهرست تمام وظایف ثبت‌شده در سیستم
        """
        # تفویض واکشی اطلاعات به لایه مخزن: حفظ جدایی منطق تجاری از کوئری‌های دیتابیس
        return self._repository.get_all()

    # ۱.۲. ویرایش جزئیات و تغییر چرخشی وضعیت وظیفه {#f1c40f, 31}
    def update_task(self, task_id: int, title: str, description: Optional[str] = None) -> TaskEntity:
        """
        ویرایش عنوان و توضیحات وظیفه ثبت‌شده همراه با اعتبارسنجی عنوان جدید و بررسی وجود وظیفه
        """
        # بررسی وجود وظیفه پیش از ویرایش: پرتاب خطای دامنه در صورت ناموجود بودن شناسه
        existing_task = self._repository.get_by_id(task_id)
        if not existing_task:
            raise TaskNotFoundError(f"وظیفه‌ای با شناسه #{task_id} یافت نشد.")

        # اعمال متد دامنه جهت اعتبارسنجی عنوان جدید و به‌روزرسانی مقادیر موجودیت
        existing_task.update_details(title=title, description=description)
        updated_task = self._repository.update(existing_task)
        if not updated_task:
            raise TaskNotFoundError(f"وظیفه‌ای با شناسه #{task_id} یافت نشد.")
        return updated_task

    def toggle_task_status(self, task_id: int) -> TaskEntity:
        """
        تغییر وضعیت وظیفه از «انجام‌نشده» به «انجام‌شده» و بالعکس
        """
        # بررسی وجود وظیفه پیش از تغییر وضعیت: جلوگیری از تغییر وضعیت رکورد ناموجود
        existing_task = self._repository.get_by_id(task_id)
        if not existing_task:
            raise TaskNotFoundError(f"وظیفه‌ای با شناسه #{task_id} یافت نشد.")

        existing_task.toggle_status()
        updated_task = self._repository.update(existing_task)
        if not updated_task:
            raise TaskNotFoundError(f"وظیفه‌ای با شناسه #{task_id} یافت نشد.")
        return updated_task

    # ۱.۳. حذف وظیفه و مدیریت خطای عدم وجود شناسه {#e74c3c, 8}
    def delete_task(self, task_id: int) -> None:
        """
        حذف وظیفه ثبت‌شده از سیستم و مدیریت شرایط تلاش برای حذف وظیفه ناموجود
        """
        # بررسی نتیجه حذف از مخزن داده: پرتاب خطای دامنه در صورت عدم وجود وظیفه
        deleted = self._repository.delete(task_id)
        if not deleted:
            raise TaskNotFoundError(f"وظیفه‌ای با شناسه #{task_id} یافت نشد.")
# ==========================================
