# ۰. فراخوانی وابستگی‌های دامنه، مدل زیرساخت و نشست دیتابیس {#2ecc71, 8}
# ==========================================
from typing import List, Optional
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.domain.entities import TaskEntity
from app.domain.interfaces import ITaskRepository
from app.infrastructure.models import TaskModel
# ==========================================

# ۱. پیاده‌سازی مخزن داده SQLite، مدیریت تراکنش و ماندگاری (Persistence) {#3498db, 97}
# ==========================================
class SQLiteTaskRepository(ITaskRepository):
    """
    پیاده‌سازی ملموس مخزن داده با استفاده از پایگاه داده SQLite و SQLAlchemy
    این کلاس به صورت جایگزین‌پذیر (Liskov Substitution) اینترفیس ITaskRepository را پیاده‌سازی می‌کند.
    """

    # ۱.۱. سازنده کلاس و ثبت رکورد جدید با حفاظت تراکنش {#2ecc71, 24}
    def __init__(self, db_session: Session):
        # تزریق نشست فعال دیتابیس: جلوگیری از ایجاد وابستگی مستقیم به نحوه ساخت نشست
        self._db = db_session

    def create(self, task: TaskEntity) -> TaskEntity:
        """افزودن وظیفه به پایگاه داده و برگرداندن موجودیت ذخیره شده"""
        # نگاشت موجودیت دامنه به مدل ORM: آماده‌سازی رکورد برای درج در جدول SQLite
        db_task = TaskModel(
            title=task.title,
            description=task.description,
            status=task.status,
            created_at=task.created_at
        )
        try:
            self._db.add(db_task)
            self._db.commit()
            # دریافت شناسه خودافزا و مقادیر ثبت‌شده: بازخوانی وضعیت رکورد از دیتابیس پس از کامیت
            self._db.refresh(db_task)
            return self._to_entity(db_task)
        except SQLAlchemyError:
            # بازگردانی ایمن تراکنش در صورت بروز خطای پایگاه داده برای جلوگیری از قفل شدن نشست
            self._db.rollback()
            raise

    # ۱.۲. متدهای بازیابی لیست و جستجو با شناسه یکتا {#1abc9c, 18}
    def get_all(self) -> List[TaskEntity]:
        """بازیابی کلیه وظایف به ترتیب نزولی زمان ثبت و شناسه (جدیدترین‌ها اول)"""
        # اعمال مرتب‌سازی قطعی با شناسه یکتا برای حفظ ترتیب هنگام ثبت هم‌زمان وظایف
        db_tasks = (
            self._db.query(TaskModel)
            .order_by(TaskModel.created_at.desc(), TaskModel.id.desc())
            .all()
        )
        return [self._to_entity(item) for item in db_tasks]

    def get_by_id(self, task_id: int) -> Optional[TaskEntity]:
        """جستجوی وظیفه بر اساس شناسه یکتا"""
        # واکشی ایمن رکورد: برگرداندن مقدار None در صورت عدم وجود شناسه در جدول
        db_task = self._db.query(TaskModel).filter(TaskModel.id == task_id).first()
        if not db_task:
            return None
        return self._to_entity(db_task)

    # ۱.۳. متدهای ویرایش و حذف در پایگاه‌داده با Rollback {#e67e22, 32}
    def update(self, task: TaskEntity) -> Optional[TaskEntity]:
        """به‌روزرسانی عنوان، توضیحات و وضعیت وظیفه در پایگاه داده SQLite"""
        # جستجوی رکورد هدف پیش از ویرایش: اطمینان از وجود رکورد در جدول دیتابیس
        db_task = self._db.query(TaskModel).filter(TaskModel.id == task.id).first()
        if not db_task:
            return None
        db_task.title = task.title
        db_task.description = task.description
        db_task.status = task.status
        try:
            # ثبت نهایی تغییرات بر روی دیسک همراه با حفاظت تراکنش
            self._db.commit()
            self._db.refresh(db_task)
            return self._to_entity(db_task)
        except SQLAlchemyError:
            self._db.rollback()
            raise

    def delete(self, task_id: int) -> bool:
        """حذف فیزیکی رکورد وظیفه از پایگاه داده SQLite"""
        # بررسی وجود رکورد پیش از حذف: بازگرداندن مقدار False در صورت ناموجود بودن شناسه
        db_task = self._db.query(TaskModel).filter(TaskModel.id == task_id).first()
        if not db_task:
            return False
        try:
            self._db.delete(db_task)
            self._db.commit()
            return True
        except SQLAlchemyError:
            self._db.rollback()
            raise

    # ۱.۴. نگاشت مدل ORM زیرساخت به موجودیت خالص دامنه {#9b59b6, 11}
    @staticmethod
    def _to_entity(model: TaskModel) -> TaskEntity:
        """تبدیل مدل زیرساخت (ORM) به موجودیت مستقل دامنه (Domain Entity)"""
        # حفظ استقلال لایه دامنه از ORM: تبدیل رکورد دیتابیس به شیء خالص TaskEntity
        return TaskEntity(
            id=model.id,
            title=model.title,
            description=model.description,
            status=model.status,
            created_at=model.created_at
        )
# ==========================================
