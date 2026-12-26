# ۰. فراخوانی ابزارهای ساخت مسیرهای وب، قالب‌های داده و وابستگی‌ها {#2ecc71, 21}
# ==========================================
# ابزار تعریف خروجی فهرستی
from typing import List
# ابزارهای مسیریابی، تزریق وابستگی، خطای وب و محدودیت عدد مسیر
from fastapi import APIRouter, Depends, HTTPException, Path, status
# فراخوانی خطای پیدا نشدن وظیفه و قرارداد لایه منطق
from app.domain.entities import TaskNotFoundError
from app.domain.interfaces import ITaskService
# فراخوانی قالب‌های اعتبارسنجی ورودی و خروجی
from app.schemas.task_schema import (
    TaskCreateSchema,
    TaskUpdateSchema,
    TaskResponseSchema,
    TaskDeleteResponseSchema,
)
# فراخوانی تابع تحویل‌دهنده سرویس منطق برنامه
from app.api.dependencies import get_task_service

# ساخت گروه مسیرهای وب که همگی با نشانی مشترک مدیریت وظایف شروع می‌شوند
router = APIRouter(prefix="/api/tasks", tags=["مدیریت وظایف"])
# ==========================================

# ۱. مسیر ثبت وظیفه جدید با دریافت داده از فرم کاربر {#e67e22, 28}
# ==========================================
@router.post(
    "",
    response_model=TaskResponseSchema,
    status_code=status.HTTP_201_CREATED,
    summary="ثبت وظیفه جدید",
    description="ایجاد یک وظیفه جدید با عنوان، توضیحات اختیاری و سطح اولویت و ذخیره در پایگاه داده"
)
def create_task(
    task_in: TaskCreateSchema,
    service: ITaskService = Depends(get_task_service)
) -> TaskResponseSchema:
    try:
        # فرستادن عنوان، توضیحات و اولویت بررسی‌شده به لایه منطق برای ثبت در پایگاه‌داده
        task = service.create_task(
            title=task_in.title,
            description=task_in.description,
            priority=task_in.priority
        )
        # تبدیل نتیجه نهایی به قالب خروجی استاندارد برای ارسال به مرورگر
        return TaskResponseSchema.model_validate(task)
    except ValueError as e:
        # در صورت بروز خطای منطقی، ارسال کد خطای ۴۰۰ همراه با پیام توضیحی فارسی
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
# ==========================================

# ۲. مسیر دریافت فهرست کامل وظایف ثبت‌شده {#3498db, 16}
# ==========================================
@router.get(
    "",
    response_model=List[TaskResponseSchema],
    status_code=status.HTTP_200_OK,
    summary="دریافت لیست وظایف",
    description="مشاهده تمامی وظایف ثبت‌شده در پایگاه داده"
)
def list_tasks(
    service: ITaskService = Depends(get_task_service)
) -> List[TaskResponseSchema]:
    # گرفتن فهرست وظایف از لایه منطق برنامه
    tasks = service.list_tasks()
    # تبدیل تک‌تک وظایف به قالب خروجی مناسب برای ارسال به مرورگر
    return [TaskResponseSchema.model_validate(task) for task in tasks]
# ==========================================

# ۳. مسیر ویرایش عنوان و توضیحات یک وظیفه مشخص {#9b59b6, 36}
# ==========================================
@router.put(
    "/{task_id}",
    response_model=TaskResponseSchema,
    status_code=status.HTTP_200_OK,
    summary="ویرایش عنوان، توضیحات و اولویت وظیفه",
    description="به‌روزرسانی عنوان، توضیحات و سطح اولویت یک وظیفه ثبت‌شده همراه با اعتبارسنجی"
)
def update_task(
    task_in: TaskUpdateSchema,
    # بررسی اینکه شماره شناسه وظیفه در نشانی حتماً عدد صحیح بزرگ‌تر از صفر باشد
    task_id: int = Path(..., ge=1, description="شناسه یکتای مثبت وظیفه"),
    service: ITaskService = Depends(get_task_service)
) -> TaskResponseSchema:
    try:
        # ارسال شماره وظیفه و مقادیر جدید شامل اولویت به لایه منطق برای ذخیره ویرایش
        updated = service.update_task(
            task_id=task_id,
            title=task_in.title,
            description=task_in.description,
            priority=task_in.priority
        )
        return TaskResponseSchema.model_validate(updated)
    except TaskNotFoundError as e:
        # اگر وظیفه‌ای با این شماره پیدا نشد، ارسال کد خطای ۴۰۴ به کاربر
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except ValueError as e:
        # در صورت خطای اعتبارسنجی در لایه منطق، ارسال کد خطای ۴۰۰
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
# ==========================================

# ۴. مسیر تغییر وضعیت وظیفه بین انجام‌نشده و انجام‌شده {#1abc9c, 24}
# ==========================================
@router.patch(
    "/{task_id}/toggle",
    response_model=TaskResponseSchema,
    status_code=status.HTTP_200_OK,
    summary="تغییر وضعیت انجام وظیفه",
    description="تغییر وضعیت وظیفه از «انجام‌نشده» به «انجام‌شده» و بالعکس"
)
def toggle_task_status(
    # بررسی مثبت بودن شماره شناسه ارسالی در نشانی
    task_id: int = Path(..., ge=1, description="شناسه یکتای مثبت وظیفه"),
    service: ITaskService = Depends(get_task_service)
) -> TaskResponseSchema:
    try:
        # تغییر وضعیت انجام کار و دریافت نسخه به‌روزشده از لایه منطق
        updated = service.toggle_task_status(task_id=task_id)
        return TaskResponseSchema.model_validate(updated)
    except TaskNotFoundError as e:
        # اگر وظیفه وجود نداشت، ارسال کد خطای ۴۰۴
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
# ==========================================

# ۵. مسیر حذف دائمی یک وظیفه ثبت‌شده {#e74c3c, 28}
# ==========================================
@router.delete(
    "/{task_id}",
    response_model=TaskDeleteResponseSchema,
    status_code=status.HTTP_200_OK,
    summary="حذف وظیفه ثبت‌شده",
    description="حذف دائمی یک وظیفه از پایگاه داده و مدیریت خطای وظیفه ناموجود"
)
def delete_task(
    # بررسی مثبت بودن شماره شناسه ارسالی در نشانی
    task_id: int = Path(..., ge=1, description="شناسه یکتای مثبت وظیفه"),
    service: ITaskService = Depends(get_task_service)
) -> TaskDeleteResponseSchema:
    try:
        # ارسال دستور حذف دائمی به لایه منطق برنامه
        service.delete_task(task_id=task_id)
        # برگرداندن پیام تایید حذف موفق به مرورگر
        return TaskDeleteResponseSchema(
            id=task_id,
            message=f"وظیفه #{task_id} با موفقیت حذف شد."
        )
    except TaskNotFoundError as e:
        # اگر چنین شناسه‌ای وجود نداشت، ارسال کد خطای ۴۰۴
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
# ==========================================
