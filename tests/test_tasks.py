# ۰. فراخوانی ابزارهای آزمون Pytest، کلاینت تست و ماژول‌های برنامه {#2ecc71, 20}
# ==========================================
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.infrastructure.database import Base, get_db
from app.domain.entities import (
    TaskEntity,
    TaskNotFoundError,
    TITLE_MIN_LENGTH,
    TITLE_MAX_LENGTH,
    DESCRIPTION_MAX_LENGTH,
)
from app.domain.interfaces import ITaskRepository
from app.infrastructure.sqlite_repository import SQLiteTaskRepository
from app.services.task_service import TaskService
# ==========================================

# ۱. پیکربندی پایگاه‌داده ایزوله در حافظه و فیکسچرهای تست {#3498db, 32}
# ==========================================
# جلوگیری از آلوده شدن دیتابیس اصلی پروژه: استفاده از SQLite موقت در حافظه رم
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(autouse=True)
def setup_test_db():
    # تضمین استقلال هر تست از تست‌های دیگر: بازسازی و پاک‌سازی کامل جداول در هر آزمون
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# جایگزینی وابستگی دیتابیس اصلی با دیتابیس تستی در کلاینت FastAPI
app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)
# ==========================================

# ۲. پیاده‌سازی مخزن تستی در حافظه جهت ارزیابی اصل لیسکوف (LSP) {#f1c40f, 39}
# ==========================================
class InMemoryTaskRepository(ITaskRepository):
    """
    پیاده‌سازی تستی در حافظه جهت نمایش اصل جانشینی لیسکوف (LSP) و تفکیک تست از دیتابیس
    """
    def __init__(self):
        # شبیه‌سازی جدول دیتابیس با لیست پایتون: حذف وابستگی تست واحد به موتور SQL
        self._items = []
        self._counter = 1

    def create(self, task: TaskEntity) -> TaskEntity:
        task.id = self._counter
        self._counter += 1
        self._items.append(task)
        return task

    def get_all(self):
        return list(reversed(self._items))

    def get_by_id(self, task_id: int):
        for item in self._items:
            if item.id == task_id:
                return item
        return None

    def update(self, task: TaskEntity):
        for idx, item in enumerate(self._items):
            if item.id == task.id:
                self._items[idx] = task
                return task
        return None

    def delete(self, task_id: int) -> bool:
        for idx, item in enumerate(self._items):
            if item.id == task_id:
                self._items.pop(idx)
                return True
        return False
# ==========================================

# ۳. آزمون‌های واحد لایه دامنه و سرویس بیزینس (Unit Tests) {#9b59b6, 51}
# ==========================================
def test_domain_entity_validation_empty_title():
    """تست سطح دامنه: جلوگیری از ایجاد وظیفه با عنوان خالی"""
    # اطمینان از پرتاب خطا در هسته دامنه هنگام دریافت رشته تهی
    with pytest.raises(ValueError):
        TaskEntity(id=None, title="")


def test_domain_entity_validation_whitespace_title():
    """تست سطح دامنه: جلوگیری از ایجاد وظیفه با عنوان شامل صرفاً فاصله"""
    # اطمینان از رد شدن رشته‌های متشکل از کاراکترهای فاصله
    with pytest.raises(ValueError):
        TaskEntity(id=None, title="     ")


def test_domain_entity_validation_length_and_whitespace_description():
    """تست سطح دامنه: بررسی حداقل و حداکثر طول عنوان/توضیحات و رد توضیحات اسپیس خالی"""
    with pytest.raises(ValueError):
        TaskEntity(id=None, title="اب")
    with pytest.raises(ValueError):
        TaskEntity(id=None, title="الف" * (TITLE_MAX_LENGTH + 1))
    with pytest.raises(ValueError):
        TaskEntity(id=None, title="عنوان معتبر", description="    ")
    with pytest.raises(ValueError):
        TaskEntity(id=None, title="عنوان معتبر", description="ت" * (DESCRIPTION_MAX_LENGTH + 1))


def test_service_with_in_memory_repo_lsp():
    """تست لایه سرویس با استفاده از مخزن تستی در حافظه (تایید اصل لیسکوف در اسپرینت ۱ و ۲)"""
    # اثبات کارکرد صحیح سرویس با هر پیاده‌سازی از اینترفیس ITaskRepository
    repo = InMemoryTaskRepository()
    service = TaskService(repository=repo)

    created = service.create_task("تسک تستی", "توضیحات تست")
    assert created.id == 1
    assert created.title == "تسک تستی"
    assert created.status == "انجام‌نشده"

    updated = service.update_task(1, "تسک ویرایش‌شده", "توضیحات جدید")
    assert updated.title == "تسک ویرایش‌شده"
    assert updated.description == "توضیحات جدید"

    toggled = service.toggle_task_status(1)
    assert toggled.status == "انجام‌شده"

    service.delete_task(1)
    assert len(service.list_tasks()) == 0

    with pytest.raises(TaskNotFoundError):
        service.delete_task(1)
# ==========================================

# ۴. آزمون‌های یکپارچگی قابلیت‌های اسپرینت اول و اعتبارسنجی دقیق طول و فاصله {#e67e22, 79}
# ==========================================
def test_api_create_task_success():
    """تست ثبت موفق وظیفه جدید از طریق API"""
    # بررسی صحت کد وضعیت ۲۰۱ و ساختار JSON بازگشتی پس از ثبت وظیفه
    response = client.post(
        "/api/tasks",
        json={"title": "یادگیری اسکرام", "description": "مطالعه کتاب راهنمای اسکرام"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] is not None
    assert data["title"] == "یادگیری اسکرام"
    assert data["description"] == "مطالعه کتاب راهنمای اسکرام"
    assert data["status"] == "انجام‌نشده"
    assert "created_at" in data


def test_api_create_task_optional_description():
    """تست ثبت وظیفه بدون توضیحات (اختیاری بودن فیلد توضیحات)"""
    # اطمینان از ثبت موفق وظیفه در صورت عدم ارسال فیلد اختیاری توضیحات
    response = client.post(
        "/api/tasks",
        json={"title": "خرید کتاب مهندسی نرم‌افزار"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "خرید کتاب مهندسی نرم‌افزار"
    assert data["description"] is None
    assert data["status"] == "انجام‌نشده"


def test_api_create_task_validation_empty_title():
    """تست جلوگیری از ثبت وظیفه با عنوان خالی (Input Validation)"""
    # بررسی بازگشت کد خطای ۴۲۲ توسط Pydantic در برابر عنوان خالی
    response = client.post(
        "/api/tasks",
        json={"title": ""}
    )
    assert response.status_code == 422


def test_api_create_task_validation_whitespace_only():
    """تست جلوگیری از ثبت وظیفه با عنوان فقط فاصله"""
    # بررسی بازگشت کد خطای ۴۲۲ در برابر عنوان شامل صرفاً فاصله سفید
    response = client.post(
        "/api/tasks",
        json={"title": "    "}
    )
    assert response.status_code == 422


def test_api_create_task_validation_length_and_whitespace_description():
    """تست رد شدن عنوان کوتاه/طولانی و جلوگیری از پذیرش توضیحات به صورت اسپیس خالی"""
    assert client.post("/api/tasks", json={"title": "  اب  "}).status_code == 422
    assert client.post("/api/tasks", json={"title": "ا" * (TITLE_MAX_LENGTH + 1)}).status_code == 422
    assert client.post("/api/tasks", json={"title": "عنوان معتبر", "description": "     "}).status_code == 422
    assert client.post(
        "/api/tasks",
        json={"title": "عنوان معتبر", "description": "ب" * (DESCRIPTION_MAX_LENGTH + 1)}
    ).status_code == 422

    # بررسی پذیرش عنوان دقیقاً در مرز حداقل طول مجاز
    boundary_ok = client.post("/api/tasks", json={"title": "ت" * TITLE_MIN_LENGTH})
    assert boundary_ok.status_code == 201


def test_api_list_tasks():
    """تست مشاهده لیست وظایف ثبت‌شده"""
    # بررسی ترتیب نزولی نمایش وظایف (قرارگیری جدیدترین وظیفه در ابتدای لیست)
    client.post("/api/tasks", json={"title": "وظیفه ۱"})
    client.post("/api/tasks", json={"title": "وظیفه ۲"})

    response = client.get("/api/tasks")
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 2
    assert tasks[0]["title"] == "وظیفه ۲"
    assert tasks[1]["title"] == "وظیفه ۱"
# ==========================================

# ۵. آزمون‌های یکپارچگی قابلیت‌های اسپرینت دوم: ویرایش، تغییر وضعیت، حذف و خطاها {#1abc9c, 118}
# ==========================================
def test_api_update_task_success():
    """تست ویرایش موفق عنوان و توضیحات یک وظیفه ثبت‌شده"""
    # ایجاد وظیفه اولیه و سپس ویرایش عنوان و توضیحات آن از طریق اندپوینت PUT
    create_res = client.post("/api/tasks", json={"title": "عنوان قدیم", "description": "توضیح قدیم"})
    task_id = create_res.json()["id"]

    update_res = client.put(
        f"/api/tasks/{task_id}",
        json={"title": "عنوان ویرایش‌شده", "description": "توضیح ویرایش‌شده"}
    )
    assert update_res.status_code == 200
    updated = update_res.json()
    assert updated["id"] == task_id
    assert updated["title"] == "عنوان ویرایش‌شده"
    assert updated["description"] == "توضیح ویرایش‌شده"


def test_api_update_task_validation_invalid_title_or_whitespace_desc():
    """تست جلوگیری از ویرایش وظیفه با عنوان نامعتبر، نقض طول یا توضیحات اسپیس خالی"""
    create_res = client.post("/api/tasks", json={"title": "عنوان معتبر اولیه", "description": "توضیح اولیه"})
    task_id = create_res.json()["id"]

    assert client.put(f"/api/tasks/{task_id}", json={"title": ""}).status_code == 422
    assert client.put(f"/api/tasks/{task_id}", json={"title": "     "}).status_code == 422
    assert client.put(f"/api/tasks/{task_id}", json={"title": "اب"}).status_code == 422
    assert client.put(f"/api/tasks/{task_id}", json={"title": "س" * (TITLE_MAX_LENGTH + 1)}).status_code == 422
    assert client.put(
        f"/api/tasks/{task_id}",
        json={"title": "عنوان معتبر جدید", "description": "    "}
    ).status_code == 422
    assert client.put(
        f"/api/tasks/{task_id}",
        json={"title": "عنوان معتبر جدید", "description": "پ" * (DESCRIPTION_MAX_LENGTH + 1)}
    ).status_code == 422

    tasks = client.get("/api/tasks").json()
    assert tasks[0]["title"] == "عنوان معتبر اولیه"
    assert tasks[0]["description"] == "توضیح اولیه"


def test_api_update_nonexistent_task_returns_404():
    """تست مدیریت شرایط نامعتبر: تلاش برای ویرایش وظیفه ناموجود"""
    # بررسی بازگشت کد خطای ۴۰۴ هنگام ارسال درخواست ویرایش برای شناسه ناموجود
    response = client.put("/api/tasks/9999", json={"title": "عنوان جدید"})
    assert response.status_code == 404
    assert client.put("/api/tasks/0", json={"title": "عنوان جدید"}).status_code == 422


def test_api_toggle_task_status_both_directions():
    """تست تغییر وضعیت وظیفه از «انجام‌نشده» به «انجام‌شده» و بالعکس"""
    # بررسی تغییر وضعیت رفت و برگشتی و ذخیره شدن آن در پایگاه داده
    create_res = client.post("/api/tasks", json={"title": "تمرین اسپرینت دوم"})
    task_id = create_res.json()["id"]
    assert create_res.json()["status"] == "انجام‌نشده"

    toggle_1 = client.patch(f"/api/tasks/{task_id}/toggle")
    assert toggle_1.status_code == 200
    assert toggle_1.json()["status"] == "انجام‌شده"

    toggle_2 = client.patch(f"/api/tasks/{task_id}/toggle")
    assert toggle_2.status_code == 200
    assert toggle_2.json()["status"] == "انجام‌نشده"


def test_api_toggle_nonexistent_task_returns_404():
    """تست مدیریت شرایط نامعتبر: تلاش برای تغییر وضعیت وظیفه ناموجود"""
    # بررسی بازگشت کد خطای ۴۰۴ هنگام تلاش برای تغییر وضعیت شناسه ناموجود
    response = client.patch("/api/tasks/9999/toggle")
    assert response.status_code == 404


def test_api_delete_task_success():
    """تست حذف موفق یک وظیفه ثبت‌شده از برنامه و پایگاه داده"""
    # ایجاد وظیفه، حذف آن و بررسی عدم وجود آن در لیست وظایف بعدی
    create_res = client.post("/api/tasks", json={"title": "وظیفه موقت برای حذف"})
    task_id = create_res.json()["id"]

    del_res = client.delete(f"/api/tasks/{task_id}")
    assert del_res.status_code == 200
    assert del_res.json()["id"] == task_id

    list_res = client.get("/api/tasks")
    assert len(list_res.json()) == 0


def test_api_delete_nonexistent_task_returns_404():
    """تست مدیریت شرایط نامعتبر: تلاش برای حذف وظیفه ناموجود"""
    # بررسی بازگشت کد خطای ۴۰۴ هنگام تلاش برای حذف شناسه ناموجود یا قبلاً حذف‌شده
    response = client.delete("/api/tasks/9999")
    assert response.status_code == 404


def test_database_persistence_across_sessions():
    """تست ماندگاری تغییرات ویرایش، وضعیت و حذف در پایگاه داده پس از بستن نشست"""
    # شبیه‌سازی بستن و باز کردن مجدد ارتباط دیتابیس برای اثبات ماندگاری کامل تغییرات اسپرینت دوم
    session1 = TestingSessionLocal()
    repo1 = SQLiteTaskRepository(session1)
    service1 = TaskService(repo1)

    t1 = service1.create_task("وظیفه پایدار ۱", "توضیح اولیه")
    t2 = service1.create_task("وظیفه پایدار ۲", "توضیح دوم")
    service1.update_task(t1.id, "وظیفه پایدار ۱ - ویرایش‌شده", "توضیح نهایی")
    service1.toggle_task_status(t1.id)
    service1.delete_task(t2.id)
    session1.close()

    session2 = TestingSessionLocal()
    repo2 = SQLiteTaskRepository(session2)
    service2 = TaskService(repo2)
    persisted_tasks = service2.list_tasks()
    session2.close()

    assert len(persisted_tasks) == 1
    assert persisted_tasks[0].title == "وظیفه پایدار ۱ - ویرایش‌شده"
    assert persisted_tasks[0].description == "توضیح نهایی"
    assert persisted_tasks[0].status == "انجام‌شده"
# ==========================================
