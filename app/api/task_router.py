# ۰. فراخوانی ابزارهای مسیریابی FastAPI، اسکیماها و وابستگی‌ها {#2ecc71, 15}
# ==========================================
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Path, status
from app.domain.entities import TaskNotFoundError
from app.domain.interfaces import ITaskService
from app.schemas.task_schema import (
    TaskCreateSchema,
    TaskUpdateSchema,
    TaskResponseSchema,
    TaskDeleteResponseSchema,
)
from app.api.dependencies import get_task_service

router = APIRouter(prefix="/api/tasks", tags=["مدیریت وظایف"])
# ==========================================

# ۱. اندپوینت ثبت وظیفه جدید در سیستم (POST /api/tasks) {#e67e22, 26}
# ==========================================
@router.post(
    "",
    response_model=TaskResponseSchema,
    status_code=status.HTTP_201_CREATED,
    summary="ثبت وظیفه جدید",
    description="ایجاد یک وظیفه جدید با عنوان و توضیحات اختیاری و ذخیره در پایگاه داده"
)
def create_task(
    task_in: TaskCreateSchema,
    service: ITaskService = Depends(get_task_service)
) -> TaskResponseSchema:
    try:
        # ارسال داده‌های اعتبارسنجی‌شده به لایه سرویس: ایجاد و ذخیره وظیفه در دیتابیس
        task = service.create_task(
            title=task_in.title,
            description=task_in.description
        )
        return TaskResponseSchema.model_validate(task)
    except ValueError as e:
        # تبدیل خطاهای منطق دامنه به پاسخ استاندارد HTTP: ارسال کد وضعیت ۴۰۰ به کلاینت
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
# ==========================================

# ۲. اندپوینت دریافت فهرست تمامی وظایف (GET /api/tasks) {#3498db, 15}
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
    # بازیابی لیست وظایف از لایه سرویس: تبدیل موجودیت‌های دامنه به مدل پاسخ استاندارد
    tasks = service.list_tasks()
    return [TaskResponseSchema.model_validate(task) for task in tasks]
# ==========================================

# ۳. اندپوینت ویرایش عنوان و توضیحات وظیفه (PUT /api/tasks/{task_id}) {#9b59b6, 33}
# ==========================================
@router.put(
    "/{task_id}",
    response_model=TaskResponseSchema,
    status_code=status.HTTP_200_OK,
    summary="ویرایش عنوان و توضیحات وظیفه",
    description="به‌روزرسانی عنوان و توضیحات یک وظیفه ثبت‌شده همراه با اعتبارسنجی عنوان جدید"
)
def update_task(
    task_in: TaskUpdateSchema,
    task_id: int = Path(..., ge=1, description="شناسه یکتای مثبت وظیفه"),
    service: ITaskService = Depends(get_task_service)
) -> TaskResponseSchema:
    try:
        # ارسال مقادیر ویرایش‌شده به سرویس: بررسی وجود وظیفه و ذخیره تغییرات در دیتابیس
        updated = service.update_task(
            task_id=task_id,
            title=task_in.title,
            description=task_in.description
        )
        return TaskResponseSchema.model_validate(updated)
    except TaskNotFoundError as e:
        # مدیریت تلاش برای ویرایش وظیفه ناموجود: بازگرداندن کد وضعیت ۴۰۴ به کلاینت
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
# ==========================================

# ۴. اندپوینت تغییر وضعیت انجام وظیفه (PATCH /api/tasks/{task_id}/toggle) {#1abc9c, 23}
# ==========================================
@router.patch(
    "/{task_id}/toggle",
    response_model=TaskResponseSchema,
    status_code=status.HTTP_200_OK,
    summary="تغییر وضعیت انجام وظیفه",
    description="تغییر وضعیت وظیفه از «انجام‌نشده» به «انجام‌شده» و بالعکس"
)
def toggle_task_status(
    task_id: int = Path(..., ge=1, description="شناسه یکتای مثبت وظیفه"),
    service: ITaskService = Depends(get_task_service)
) -> TaskResponseSchema:
    try:
        # فراخوانی سرویس تغییر وضعیت: ذخیره وضعیت جدید در پایگاه داده SQLite
        updated = service.toggle_task_status(task_id=task_id)
        return TaskResponseSchema.model_validate(updated)
    except TaskNotFoundError as e:
        # مدیریت تلاش برای تغییر وضعیت وظیفه ناموجود: بازگرداندن کد وضعیت ۴۰۴
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
# ==========================================

# ۵. اندپوینت حذف وظیفه ثبت‌شده (DELETE /api/tasks/{task_id}) {#e74c3c, 26}
# ==========================================
@router.delete(
    "/{task_id}",
    response_model=TaskDeleteResponseSchema,
    status_code=status.HTTP_200_OK,
    summary="حذف وظیفه ثبت‌شده",
    description="حذف دائمی یک وظیفه از پایگاه داده و مدیریت خطای وظیفه ناموجود"
)
def delete_task(
    task_id: int = Path(..., ge=1, description="شناسه یکتای مثبت وظیفه"),
    service: ITaskService = Depends(get_task_service)
) -> TaskDeleteResponseSchema:
    try:
        # حذف رکورد از طریق سرویس بیزینس: اطمینان از پاک‌سازی پایدار در دیتابیس
        service.delete_task(task_id=task_id)
        return TaskDeleteResponseSchema(
            id=task_id,
            message=f"وظیفه #{task_id} با موفقیت حذف شد."
        )
    except TaskNotFoundError as e:
        # مدیریت تلاش برای حذف وظیفه ناموجود: بازگرداندن کد وضعیت ۴۰۴
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
# ==========================================
