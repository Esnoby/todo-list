# ۰. فراخوانی ابزارهای دسترسی به پایگاه‌داده و مدل وظیفه {#2ecc71, 12}
# ==========================================
# ابزارهای مشخص کردن نوع فهرست و مقدار اختیاری
from typing import List, Optional
# کلاس خطاهای پایگاه‌داده برای بازگرداندن ایمن تغییرات در زمان خرابی
from sqlalchemy.exc import SQLAlchemyError
# کلاس نشست فعال ارتباط با پایگاه‌داده
from sqlalchemy.orm import Session
# فراخوانی موجودیت، اولویت پیش‌فرض، قرارداد مخزن و مدل جدول پایگاه‌داده
from app.domain.entities import TaskEntity, DEFAULT_PRIORITY
from app.domain.interfaces import ITaskRepository
from app.infrastructure.models import TaskModel
# ==========================================

# ۱. پیاده‌سازی عملیات خواندن و نوشتن در پایگاه‌داده محلی {#3498db, 101}
# ==========================================
class SQLiteTaskRepository(ITaskRepository):
    """
    این کلاس مسئول تبدیل دستورات برنامه به عملیات واقعی ثبت، جستجو، ویرایش و حذف در پایگاه‌داده است
    """

    def __init__(self, db_session: Session):
        # دریافت نشست آماده پایگاه‌داده و ذخیره آن درون ویژگی خصوصی کلاس
        self._db = db_session

    def create(self, task: TaskEntity) -> TaskEntity:
        """ثبت یک وظیفه جدید در جدول پایگاه‌داده و برگرداندن نسخه ذخیره‌شده"""
        # تبدیل شیء وظیفه به یک ردیف آماده برای درج در جدول
        db_task = TaskModel(
            title=task.title,
            description=task.description,
            status=task.status,
            priority=task.priority,
            created_at=task.created_at
        )
        try:
            # افزودن ردیف جدید و ثبت قطعی آن روی فایل پایگاه‌داده
            self._db.add(db_task)
            self._db.commit()
            # خواندن دوباره ردیف برای دریافت شماره یکتای تولیدشده توسط پایگاه‌داده
            self._db.refresh(db_task)
            return self._to_entity(db_task)
        except SQLAlchemyError:
            # در صورت بروز هر خطا، تغییرات نیمه‌کاره به عقب برگردانده می‌شوند
            self._db.rollback()
            raise

    def get_all(self) -> List[TaskEntity]:
        """دریافت فهرست تمام وظایف به ترتیب جدیدترین زمان ثبت و شناسه"""
        # مرتب‌سازی نزولی ابتدا بر اساس تاریخ و سپس شماره یکتا برای ترتیب قطعی
        db_tasks = (
            self._db.query(TaskModel)
            .order_by(TaskModel.created_at.desc(), TaskModel.id.desc())
            .all()
        )
        # تبدیل تمام ردیف‌های جدول به موجودیت‌های مستقل برنامه
        return [self._to_entity(item) for item in db_tasks]

    def get_by_id(self, task_id: int) -> Optional[TaskEntity]:
        """پیدا کردن یک وظیفه خاص با شماره یکتای آن"""
        # جستجو در جدول بر اساس ستون شناسه و گرفتن اولین نتیجه یا مقدار خالی
        db_task = self._db.query(TaskModel).filter(TaskModel.id == task_id).first()
        if not db_task:
            return None
        return self._to_entity(db_task)

    def update(self, task: TaskEntity) -> Optional[TaskEntity]:
        """ذخیره مقادیر ویرایش‌شده یا وضعیت جدید یک وظیفه در پایگاه‌داده"""
        # پیدا کردن ردیف قدیمی در جدول پیش از اعمال تغییر
        db_task = self._db.query(TaskModel).filter(TaskModel.id == task.id).first()
        if not db_task:
            return None
        # جایگزینی عنوان، توضیحات، وضعیت و اولویت جدید روی ردیف جدول
        db_task.title = task.title
        db_task.description = task.description
        db_task.status = task.status
        db_task.priority = task.priority
        try:
            # تایید نهایی تغییرات روی فایل پایگاه‌داده و بازخوانی ردیف
            self._db.commit()
            self._db.refresh(db_task)
            return self._to_entity(db_task)
        except SQLAlchemyError:
            # لغو تغییرات در صورت خطای نوشتن برای سالم ماندن پایگاه‌داده
            self._db.rollback()
            raise

    def delete(self, task_id: int) -> bool:
        """حذف کامل یک ردیف وظیفه از پایگاه‌داده"""
        # بررسی اینکه آیا ردیفی با این شماره وجود دارد یا خیر
        db_task = self._db.query(TaskModel).filter(TaskModel.id == task_id).first()
        if not db_task:
            return False
        try:
            # حذف ردیف و ثبت نهایی تغییر روی دیسک
            self._db.delete(db_task)
            self._db.commit()
            return True
        except SQLAlchemyError:
            # بازگردانی تراکنش در صورت بروز خطا هنگام حذف
            self._db.rollback()
            raise

    @staticmethod
    def _to_entity(model: TaskModel) -> TaskEntity:
        """تبدیل ردیف جدول پایگاه‌داده به موجودیت مستقل هسته برنامه"""
        # ساخت شیء مستقل از روی مقادیر ستون‌های جدول
        return TaskEntity(
            id=model.id,
            title=model.title,
            description=model.description,
            status=model.status,
            priority=model.priority or DEFAULT_PRIORITY,
            created_at=model.created_at
        )
# ==========================================
