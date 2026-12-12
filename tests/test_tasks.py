# ۰. فراخوانی ابزارهای آزمون Pytest، کلاینت تست و ماژول‌های برنامه {#2ecc71, 23}
# ==========================================
import re
from datetime import datetime
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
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

# ۱. پیکربندی پایگاه‌داده ایزوله در حافظه و فیکسچرهای تست {#3498db, 34}
# ==========================================
# ۱.۱. پیکربندی موتور SQLite آزمایشی در حافظه رم {#f1c40f, 11}
# جلوگیری از آلوده شدن دیتابیس اصلی پروژه: استفاده از SQLite موقت در حافظه رم
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


# ۱.۲. فیکسچر بازسازی جداول و جایگزینی وابستگی دیتابیس {#1abc9c, 19}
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

# ۲. پیاده‌سازی مخزن تستی در حافظه جهت ارزیابی اصل لیسکوف (LSP) {#f1c40f, 41}
# ==========================================
class InMemoryTaskRepository(ITaskRepository):
    """
    پیاده‌سازی تستی در حافظه جهت نمایش اصل جانشینی لیسکوف (LSP) و تفکیک تست از دیتابیس
    """
    # ۲.۱. متدهای ایجاد و بازیابی در مخزن تستی حافظه {#3498db, 20}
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

    # ۲.۲. متدهای ویرایش و حذف در مخزن تستی حافظه {#9b59b6, 13}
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

# ۳. آزمون‌های واحد لایه دامنه و سرویس بیزینس (Unit Tests) {#9b59b6, 50}
# ==========================================
# ۳.۱. آزمون‌های مستقیم قوانین اعتبارسنجی موجودیت دامنه {#e67e22, 24}
def test_domain_entity_validation_empty_title():
    """تست سطح دامنه: جلوگیری از ایجاد وظیفه با عنوان خالی"""
    with pytest.raises(ValueError):
        TaskEntity(id=None, title="")


def test_domain_entity_validation_whitespace_title():
    """تست سطح دامنه: جلوگیری از ایجاد وظیفه با عنوان شامل صرفاً فاصله"""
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


# ۳.۲. آزمون سرویس با مخزن حافظه جهت تایید اصل لیسکوف (LSP) {#2ecc71, 22}
def test_service_with_in_memory_repo_lsp():
    """تست لایه سرویس با استفاده از مخزن تستی در حافظه (تایید اصل لیسکوف)"""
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

# ۴. آزمون‌های یکپارچگی ایجاد، مشاهده، EP و BVA (فاز اول و دوم) {#e67e22, 71}
# ==========================================
# ۴.۱. آزمون‌های ایجاد وظیفه و تکنیک‌های EP و BVA {#3498db, 56}
def test_api_create_task_success():
    """TC-01: تست ثبت موفق وظیفه جدید با عنوان و توضیحات معتبر (Equivalence Partitioning - Valid)"""
    response = client.post(
        "/api/tasks",
        json={"title": "  یادگیری اسکرام  ", "description": "  مطالعه کتاب راهنمای اسکرام  "}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] is not None
    assert data["title"] == "یادگیری اسکرام"
    assert data["description"] == "مطالعه کتاب راهنمای اسکرام"
    assert data["status"] == "انجام‌نشده"
    assert data["created_at"].endswith("Z")


def test_api_create_task_optional_description():
    """TC-02: تست ثبت وظیفه بدون توضیحات (اختیاری بودن فیلد توضیحات)"""
    response = client.post(
        "/api/tasks",
        json={"title": "خرید کتاب مهندسی نرم‌افزار"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "خرید کتاب مهندسی نرم‌افزار"
    assert data["description"] is None
    assert data["status"] == "انجام‌نشده"


def test_api_create_task_validation_empty_and_whitespace_title():
    """TC-03: تست رد عنوان خالی و صرفاً فاصله در ایجاد وظیفه (EP - Invalid)"""
    assert client.post("/api/tasks", json={"title": ""}).status_code == 422
    assert client.post("/api/tasks", json={"title": "    "}).status_code == 422


def test_api_create_task_title_bva_boundaries():
    """TC-04: تست تحلیل مقادیر مرزی برای طول عنوان در ایجاد وظیفه (BVA: 2, 3, 100, 101)"""
    assert client.post("/api/tasks", json={"title": "اب"}).status_code == 422
    assert client.post("/api/tasks", json={"title": "  اب  "}).status_code == 422
    assert client.post("/api/tasks", json={"title": "ت" * TITLE_MIN_LENGTH}).status_code == 201
    assert client.post("/api/tasks", json={"title": "م" * TITLE_MAX_LENGTH}).status_code == 201
    assert client.post("/api/tasks", json={"title": "ا" * (TITLE_MAX_LENGTH + 1)}).status_code == 422


def test_api_create_task_description_ep_and_bva():
    """TC-05: تست EP و BVA برای فیلد توضیحات (اسپیس خالی نامعتبر و مرز 500/501 کاراکتر)"""
    assert client.post("/api/tasks", json={"title": "عنوان معتبر", "description": "     "}).status_code == 422
    assert client.post(
        "/api/tasks",
        json={"title": "عنوان معتبر", "description": "د" * DESCRIPTION_MAX_LENGTH}
    ).status_code == 201
    assert client.post(
        "/api/tasks",
        json={"title": "عنوان معتبر", "description": "ب" * (DESCRIPTION_MAX_LENGTH + 1)}
    ).status_code == 422


# ۴.۲. آزمون مشاهده فهرست وظایف و ترتیب نزولی {#1abc9c, 11}
def test_api_list_tasks():
    """TC-06: تست مشاهده لیست وظایف ثبت‌شده و ترتیب نزولی جدیدترین وظایف"""
    client.post("/api/tasks", json={"title": "وظیفه اول"})
    client.post("/api/tasks", json={"title": "وظیفه دوم"})

    response = client.get("/api/tasks")
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 2
    assert tasks[0]["title"] == "وظیفه دوم"
    assert tasks[1]["title"] == "وظیفه اول"
# ==========================================

# ۵. آزمون‌های ویرایش، تغییر وضعیت، حذف، خطاهای نامعتبر و ماندگاری {#1abc9c, 111}
# ==========================================
# ۵.۱. آزمون‌های ویرایش، اعتبارسنجی مرزی ویرایش و خطای شناسه {#9b59b6, 47}
def test_api_update_task_success():
    """TC-07: تست ویرایش موفق عنوان و توضیحات یک وظیفه ثبت‌شده"""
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


def test_api_update_task_bva_and_invalid_inputs():
    """TC-08: تست BVA و اعتبارسنجی در ویرایش وظیفه و دست‌نخورده ماندن مقدار قبلی"""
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

    assert client.put(
        f"/api/tasks/{task_id}",
        json={"title": "س" * TITLE_MAX_LENGTH, "description": "پ" * DESCRIPTION_MAX_LENGTH}
    ).status_code == 200


def test_api_update_nonexistent_and_invalid_id():
    """TC-09: تست مدیریت شرایط نامعتبر در ویرایش (شناسه ناموجود 404 و شناسه <= 0 با 422)"""
    assert client.put("/api/tasks/9999", json={"title": "عنوان جدید"}).status_code == 404
    assert client.put("/api/tasks/0", json={"title": "عنوان جدید"}).status_code == 422
    assert client.put("/api/tasks/-3", json={"title": "عنوان جدید"}).status_code == 422


# ۵.۲. آزمون‌های تغییر وضعیت رفت و برگشتی و حذف وظیفه {#f1c40f, 36}
def test_api_toggle_task_status_both_directions():
    """TC-10: تست تغییر وضعیت رفت و برگشتی وظیفه بین انجام‌نشده و انجام‌شده"""
    create_res = client.post("/api/tasks", json={"title": "تمرین فاز دوم"})
    task_id = create_res.json()["id"]
    assert create_res.json()["status"] == "انجام‌نشده"

    toggle_1 = client.patch(f"/api/tasks/{task_id}/toggle")
    assert toggle_1.status_code == 200
    assert toggle_1.json()["status"] == "انجام‌شده"

    toggle_2 = client.patch(f"/api/tasks/{task_id}/toggle")
    assert toggle_2.status_code == 200
    assert toggle_2.json()["status"] == "انجام‌نشده"


def test_api_toggle_nonexistent_and_invalid_id():
    """TC-11: تست تغییر وضعیت برای وظیفه ناموجود (404) و شناسه نامعتبر (422)"""
    assert client.patch("/api/tasks/9999/toggle").status_code == 404
    assert client.patch("/api/tasks/0/toggle").status_code == 422


def test_api_delete_task_and_nonexistent_errors():
    """TC-12: تست حذف موفق وظیفه و خطای 404 برای حذف مجدد یا شناسه ناموجود"""
    create_res = client.post("/api/tasks", json={"title": "وظیفه موقت برای حذف"})
    task_id = create_res.json()["id"]

    del_res = client.delete(f"/api/tasks/{task_id}")
    assert del_res.status_code == 200
    assert del_res.json()["id"] == task_id
    assert len(client.get("/api/tasks").json()) == 0

    assert client.delete(f"/api/tasks/{task_id}").status_code == 404
    assert client.delete("/api/tasks/9999").status_code == 404
    assert client.delete("/api/tasks/0").status_code == 422


# ۵.۳. آزمون ماندگاری داده‌ها بین نشست‌های مجزای پایگاه‌داده {#e67e22, 23}
def test_database_persistence_across_sessions():
    """TC-13: تست ماندگاری تغییرات ایجاد، ویرایش، تغییر وضعیت و حذف بین نشست‌های مجزا"""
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

# ۶. آزمون‌های رگرسیون و امنیتی مربوط به خطاهای کشف‌شده در فاز دوم {#e74c3c, 59}
# ==========================================
# ۶.۱. آزمون رگرسیون امنیت DOM XSS و هدرهای HTTP (DEF-01) {#3498db, 20}
def test_frontend_xss_safety_and_security_headers():
    """TC-14 (رگرسیون DEF-01): اطمینان از عدم استفاده از innerHTML ناامن برای عنوان در JS و وجود هدرهای امنیتی"""
    home_res = client.get("/")
    assert home_res.status_code == 200
    assert home_res.headers.get("X-Content-Type-Options") == "nosniff"
    assert home_res.headers.get("X-Frame-Options") == "DENY"
    assert home_res.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"

    js_res = client.get("/static/js/app.js")
    assert js_res.status_code == 200
    # اطمینان از اینکه هیچ انتساب غیرتهی به innerHTML در کل کد فرانت‌اند وجود ندارد
    inner_html_assignments = re.findall(r"\.innerHTML\s*=\s*([^\r\n;]+)", js_res.text)
    assert all(val.strip() in ("''", '""') for val in inner_html_assignments), inner_html_assignments

    xss_payload = "<img src=x onerror=alert(1)>"
    res = client.post("/api/tasks", json={"title": xss_payload})
    assert res.status_code == 201
    assert res.json()["title"] == xss_payload


# ۶.۲. آزمون‌های رگرسیون ترتیب قطعی و Rollback مخزن (DEF-03) {#9b59b6, 35}
def test_deterministic_tiebreaker_sort_order_for_same_timestamp():
    """TC-15 (رگرسیون DEF-03): حفظ ترتیب نزولی شناسه هنگام برابری دقیق زمان ایجاد (timestamp)"""
    fixed_time = datetime(2026, 12, 9, 12, 0, 0)
    session = TestingSessionLocal()
    repo = SQLiteTaskRepository(session)
    t1 = repo.create(TaskEntity(id=None, title="وظیفه اول هم‌زمان", created_at=fixed_time))
    t2 = repo.create(TaskEntity(id=None, title="وظیفه دوم هم‌زمان", created_at=fixed_time))
    results = repo.get_all()
    session.close()

    assert [item.id for item in results] == [t2.id, t1.id]


def test_sqlite_repository_rollback_on_commit_error():
    """TC-16 (رگرسیون DEF-03): بازگردانی تراکنش (Rollback) هنگام بروز خطای SQLAlchemy در پایگاه داده"""
    session = TestingSessionLocal()
    repo = SQLiteTaskRepository(session)
    rollback_called = False
    original_rollback = session.rollback

    def spy_rollback():
        nonlocal rollback_called
        rollback_called = True
        original_rollback()

    def failing_commit():
        raise SQLAlchemyError("Simulated DB failure")

    session.rollback = spy_rollback
    session.commit = failing_commit

    with pytest.raises(SQLAlchemyError):
        repo.create(TaskEntity(id=None, title="تسک خطادار"))
    assert rollback_called is True
    session.close()
# ==========================================
