# ۰. فراخوانی ابزار تزریق خودکار وابستگی‌ها و لایه‌های برنامه {#2ecc71, 11}
# ==========================================
# ابزار فریمورک وب برای اتصال خودکار توابع کمکی به مسیرهای درخواست
from fastapi import Depends
# کلاس نشست پایگاه‌داده
from sqlalchemy.orm import Session
# تابع تولید نشست پایگاه‌داده و لایه‌های دامنه و زیرساخت
from app.infrastructure.database import get_db
from app.domain.interfaces import ITaskRepository, ITaskService
from app.infrastructure.sqlite_repository import SQLiteTaskRepository
from app.services.task_service import TaskService
# ==========================================

# ۱. توابع آماده‌سازی و تحویل خودکار مخزن و سرویس به مسیرهای وب {#f1c40f, 18}
# ==========================================
def get_task_repository(db: Session = Depends(get_db)) -> ITaskRepository:
    """
    ساخت خودکار مخزن پایگاه‌داده و تحویل آن به بخش منطق برنامه
    """
    # دریافت نشست پایگاه‌داده و ساخت یک نمونه از کلاس ذخیره‌سازی محلی
    return SQLiteTaskRepository(db_session=db)


def get_task_service(
    repo: ITaskRepository = Depends(get_task_repository)
) -> ITaskService:
    """
    ساخت خودکار بخش منطق برنامه با تزریق مخزن داده به آن
    """
    # دریافت مخزن آماده و تحویل لایه سرویس به کنترلر مسیرهای وب
    return TaskService(repository=repo)
# ==========================================
