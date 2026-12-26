# ۰. فراخوانی ابزارهای آزمون خودکار، پایگاه‌داده آزمایشی و اجزای برنامه {#2ecc71, 31}
# ==========================================
# ابزار جستجوی الگوهای متنی برای بررسی امنیتی کد اسکریپت صفحه
import re
# ابزار ساخت تاریخ آزمایشی در آزمون‌های مرتب‌سازی
from datetime import datetime
# ابزار اجرای آزمون‌های خودکار
import pytest
# ابزار شبیه‌سازی ارسال درخواست کاربر بدون نیاز به روشن کردن واقعی سرور
from fastapi.testclient import TestClient
# ابزارهای ساخت پایگاه‌داده موقت داخل حافظه رم برای آزمون‌های ایزوله
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# فراخوانی برنامه اصلی، پایگاه‌داده، تابع مهاجرت، موجودیت‌ها، قراردادها و سرویس برنامه
from app.main import app
from app.infrastructure.database import Base, get_db, run_migrations
from app.domain.entities import (
    TaskEntity,
    TaskNotFoundError,
    TITLE_MIN_LENGTH,
    TITLE_MAX_LENGTH,
    DESCRIPTION_MAX_LENGTH,
    VALID_PRIORITIES,
    DEFAULT_PRIORITY,
)
from app.domain.interfaces import ITaskRepository
from app.infrastructure.sqlite_repository import SQLiteTaskRepository
from app.services.task_service import TaskService
# ==========================================

# ۱. راه‌اندازی پایگاه‌داده موقت داخل حافظه رم و اتصال کلاینت آزمون {#3498db, 34}
# ==========================================
# ساخت پایگاه‌داده موقت درون حافظه رم تا به فایل اصلی داده‌های کاربر آسیبی نرسد
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

# ایجاد موتور پایگاه‌داده آزمایشی با اشتراک نشست برای تمام بخش‌های آزمون
test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


# این تابع خودکار قبل و بعد از هر آزمون جدول‌ها را می‌سازد و پاک می‌کند تا آزمون‌ها تداخل نداشته باشند
@pytest.fixture(autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


# تابع جایگزین که به جای پایگاه‌داده واقعی، پایگاه‌داده آزمایشی را به برنامه تحویل می‌دهد
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# جایگزینی وابستگی پایگاه‌داده اصلی برنامه با نسخه آزمایشی و ساخت کلاینت آزمون
app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)
# ==========================================

# ۲. مخزن آزمایشی داخل حافظه برای بررسی قابل جایگزین بودن مخازن {#f1c40f, 44}
# ==========================================
class InMemoryTaskRepository(ITaskRepository):
    """
    نسخه آزمایشی مخزن داده که اطلاعات را به جای پایگاه‌داده درون فهرست حافظه رم نگه می‌دارد
    """
    def __init__(self):
        # لیست آزمایشی نگهداری وظایف و شمارنده شماره یکتا
        self._items = []
        self._counter = 1

    def create(self, task: TaskEntity) -> TaskEntity:
        # دادن شماره یکتا به وظیفه و ذخیره آن در فهرست حافظه
        task.id = self._counter
        self._counter += 1
        self._items.append(task)
        return task

    def get_all(self):
        # برگرداندن فهرست به صورت برعکس تا جدیدترین وظیفه اول باشد
        return list(reversed(self._items))

    def get_by_id(self, task_id: int):
        # جستجو میان وظایف ذخیره‌شده بر اساس شماره یکتا
        for item in self._items:
            if item.id == task_id:
                return item
        return None

    def update(self, task: TaskEntity):
        # جایگزین کردن وظیفه ویرایش‌شده درون فهرست آزمایشی
        for idx, item in enumerate(self._items):
            if item.id == task.id:
                self._items[idx] = task
                return task
        return None

    def delete(self, task_id: int) -> bool:
        # حذف وظیفه از فهرست آزمایشی در صورت پیدا شدن شماره یکتا
        for idx, item in enumerate(self._items):
            if item.id == task_id:
                self._items.pop(idx)
                return True
        return False
# ==========================================

# ۳. آزمون‌های واحد لایه هسته و منطق برنامه {#9b59b6, 56}
# ==========================================
def test_domain_entity_validation_empty_title():
    """آزمون هسته برنامه: اطمینان از خطا دادن هنگام ثبت عنوان کاملاً خالی"""
    # انتظار داریم ساخت وظیفه با عنوان خالی باعث خطای مقدار شود
    with pytest.raises(ValueError):
        TaskEntity(id=None, title="")


def test_domain_entity_validation_whitespace_title():
    """آزمون هسته برنامه: اطمینان از رد شدن عنوانی که فقط فاصله است"""
    with pytest.raises(ValueError):
        TaskEntity(id=None, title="     ")


def test_domain_entity_validation_length_and_whitespace_description():
    """آزمون هسته برنامه: بررسی حداقل و حداکثر طول عنوان و توضیحات و رد توضیحات فاصله خالی"""
    # عنوان کمتر از حداقل سه حرف باید خطا بدهد
    with pytest.raises(ValueError):
        TaskEntity(id=None, title="اب")
    # عنوان بیشتر از سقف صد حرف باید خطا بدهد
    with pytest.raises(ValueError):
        TaskEntity(id=None, title="الف" * (TITLE_MAX_LENGTH + 1))
    # توضیحات به صورت فقط فاصله خالی باید خطا بدهد
    with pytest.raises(ValueError):
        TaskEntity(id=None, title="عنوان معتبر", description="    ")
    # توضیحات بیشتر از سقف پانصد حرف باید خطا بدهد
    with pytest.raises(ValueError):
        TaskEntity(id=None, title="عنوان معتبر", description="ت" * (DESCRIPTION_MAX_LENGTH + 1))


def test_service_with_in_memory_repo_lsp():
    """آزمون سرویس منطق برنامه با مخزن حافظه برای تایید جایگزینی‌پذیری مخزن‌ها"""
    # ساخت سرویس با مخزن حافظه به جای پایگاه‌داده واقعی
    repo = InMemoryTaskRepository()
    service = TaskService(repository=repo)

    # آزمودن ثبت، ویرایش، تغییر وضعیت و حذف پشت سر هم در لایه منطق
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

    # تلاش برای حذف دوباره همان وظیفه حذف‌شده باید خطای پیدا نشدن وظیفه بدهد
    with pytest.raises(TaskNotFoundError):
        service.delete_task(1)
# ==========================================

# ۴. آزمون‌های یکپارچگی ایجاد و مشاهده وظایف و بررسی مرزهای ورودی {#e67e22, 80}
# ==========================================
def test_api_create_task_success():
    """آزمون ثبت موفق وظیفه جدید همراه با حذف فاصله‌های اضافی و برچسب ساعت جهانی"""
    # ارسال درخواست ثبت با فاصله اضافی در ابتدا و انتهای متن
    response = client.post(
        "/api/tasks",
        json={"title": "  یادگیری اسکرام  ", "description": "  مطالعه کتاب راهنمای اسکرام  "}
    )
    # کد دویست و یک یعنی وظیفه با موفقیت ساخته شد
    assert response.status_code == 201
    data = response.json()
    assert data["id"] is not None
    # مطمئن می‌شویم فاصله‌های ابتدا و انتها تمیز شده‌اند
    assert data["title"] == "یادگیری اسکرام"
    assert data["description"] == "مطالعه کتاب راهنمای اسکرام"
    assert data["status"] == "انجام‌نشده"
    # بررسی وجود علامت زمان جهانی در انتهای ساعت برای نمایش دقیق در مرورگر
    assert data["created_at"].endswith("Z")


def test_api_create_task_optional_description():
    """آزمون ثبت موفق وظیفه بدون ارسال فیلد اختیاری توضیحات"""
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
    """آزمون جلوگیری از ثبت وظیفه با عنوان خالی یا فقط فاصله با کد خطای ۴۲۲"""
    assert client.post("/api/tasks", json={"title": ""}).status_code == 422
    assert client.post("/api/tasks", json={"title": "    "}).status_code == 422


def test_api_create_task_title_bva_boundaries():
    """آزمون مقادیر مرزی طول عنوان شامل دو، سه، صد و صد و یک کاراکتر"""
    # دو حرف یا دو حرف همراه با فاصله باید با کد ۴۲۲ رد شوند
    assert client.post("/api/tasks", json={"title": "اب"}).status_code == 422
    assert client.post("/api/tasks", json={"title": "  اب  "}).status_code == 422
    # دقیقاً سه حرف (حداقل) و صد حرف (حداکثر) باید با کد ۲۰۱ پذیرفته شوند
    assert client.post("/api/tasks", json={"title": "ت" * TITLE_MIN_LENGTH}).status_code == 201
    assert client.post("/api/tasks", json={"title": "م" * TITLE_MAX_LENGTH}).status_code == 201
    # صد و یک حرف (بیشتر از سقف) باید با کد ۴۲۲ رد شود
    assert client.post("/api/tasks", json={"title": "ا" * (TITLE_MAX_LENGTH + 1)}).status_code == 422


def test_api_create_task_description_ep_and_bva():
    """آزمون رد توضیحات به صورت فاصله خالی و بررسی مرز پانصد و پانصد و یک کاراکتر"""
    # توضیحات فقط فاصله باید با کد ۴۲۲ رد شود
    assert client.post("/api/tasks", json={"title": "عنوان معتبر", "description": "     "}).status_code == 422
    # پانصد کاراکتر مجاز است و ثبت می‌شود
    assert client.post(
        "/api/tasks",
        json={"title": "عنوان معتبر", "description": "د" * DESCRIPTION_MAX_LENGTH}
    ).status_code == 201
    # پانصد و یک کاراکتر غیرمجاز است و رد می‌شود
    assert client.post(
        "/api/tasks",
        json={"title": "عنوان معتبر", "description": "ب" * (DESCRIPTION_MAX_LENGTH + 1)}
    ).status_code == 422


def test_api_list_tasks():
    """آزمون دریافت فهرست وظایف و اطمینان از قرار گرفتن جدیدترین وظیفه در بالا"""
    client.post("/api/tasks", json={"title": "وظیفه اول"})
    client.post("/api/tasks", json={"title": "وظیفه دوم"})

    response = client.get("/api/tasks")
    # کد دویست یعنی دریافت لیست موفق بود و ترتیب نیز نزولی است
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 2
    assert tasks[0]["title"] == "وظیفه دوم"
    assert tasks[1]["title"] == "وظیفه اول"
# ==========================================

# ۵. آزمون‌های ویرایش، تغییر وضعیت، حذف، خطاهای نامعتبر و ماندگاری {#1abc9c, 121}
# ==========================================
def test_api_update_task_success():
    """آزمون ویرایش موفق عنوان و توضیحات یک وظیفه ثبت‌شده"""
    # ابتدا یک وظیفه می‌سازیم تا شماره آن را به دست بیاوریم
    create_res = client.post("/api/tasks", json={"title": "عنوان قدیم", "description": "توضیح قدیم"})
    task_id = create_res.json()["id"]

    # سپس درخواست ویرایش روی همان شماره ارسال و تغییرات بررسی می‌شوند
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
    """آزمون بررسی قوانین اعتبارسنجی و مرزهای طول هنگام ویرایش وظیفه"""
    create_res = client.post("/api/tasks", json={"title": "عنوان معتبر اولیه", "description": "توضیح اولیه"})
    task_id = create_res.json()["id"]

    # تمام ورودی‌های نامعتبر در ویرایش باید با کد ۴۲۲ رد شوند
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

    # ویرایش دقیقاً روی سقف مجاز صد حرف عنوان و پانصد حرف توضیحات باید موفق باشد
    assert client.put(
        f"/api/tasks/{task_id}",
        json={"title": "س" * TITLE_MAX_LENGTH, "description": "پ" * DESCRIPTION_MAX_LENGTH}
    ).status_code == 200


def test_api_update_nonexistent_and_invalid_id():
    """آزمون مدیریت ویرایش وظیفه ناموجود و شماره شناسه نامعتبر"""
    # شناسه ناموجود ۹۹۹۹ باید خطای ۴۰۴ بدهد و شناسه صفر یا منفی باید خطای ۴۲۲ بدهد
    assert client.put("/api/tasks/9999", json={"title": "عنوان جدید"}).status_code == 404
    assert client.put("/api/tasks/0", json={"title": "عنوان جدید"}).status_code == 422
    assert client.put("/api/tasks/-3", json={"title": "عنوان جدید"}).status_code == 422


def test_api_toggle_task_status_both_directions():
    """آزمون تغییر وضعیت وظیفه از انجام‌نشده به انجام‌شده و برگشت دوباره آن"""
    create_res = client.post("/api/tasks", json={"title": "تمرین فاز دوم"})
    task_id = create_res.json()["id"]
    assert create_res.json()["status"] == "انجام‌نشده"

    # تغییر اول باید وضعیت را به انجام‌شده ببرد
    toggle_1 = client.patch(f"/api/tasks/{task_id}/toggle")
    assert toggle_1.status_code == 200
    assert toggle_1.json()["status"] == "انجام‌شده"

    # تغییر دوم باید وضعیت را دوباره به انجام‌نشده برگرداند
    toggle_2 = client.patch(f"/api/tasks/{task_id}/toggle")
    assert toggle_2.status_code == 200
    assert toggle_2.json()["status"] == "انجام‌نشده"


def test_api_toggle_nonexistent_and_invalid_id():
    """آزمون تغییر وضعیت برای شناسه ناموجود و شماره شناسه غیرمثبت"""
    assert client.patch("/api/tasks/9999/toggle").status_code == 404
    assert client.patch("/api/tasks/0/toggle").status_code == 422


def test_api_delete_task_and_nonexistent_errors():
    """آزمون حذف موفق وظیفه و بررسی خطای حذف مجدد یا ناموجود"""
    create_res = client.post("/api/tasks", json={"title": "وظیفه موقت برای حذف"})
    task_id = create_res.json()["id"]

    # حذف موفق با کد دویست و خالی شدن فهرست وظایف
    del_res = client.delete(f"/api/tasks/{task_id}")
    assert del_res.status_code == 200
    assert del_res.json()["id"] == task_id
    assert len(client.get("/api/tasks").json()) == 0

    # تلاش دوباره برای حذف همان وظیفه یا شناسه ناموجود باید خطای ۴۰۴ بدهد
    assert client.delete(f"/api/tasks/{task_id}").status_code == 404
    assert client.delete("/api/tasks/9999").status_code == 404
    assert client.delete("/api/tasks/0").status_code == 422


def test_database_persistence_across_sessions():
    """آزمون ماندگاری تغییرات ایجاد، ویرایش، تغییر وضعیت و حذف پس از بستن ارتباط"""
    # باز کردن نشست اول و انجام کامل چرخه ایجاد، ویرایش، تغییر وضعیت و حذف
    session1 = TestingSessionLocal()
    repo1 = SQLiteTaskRepository(session1)
    service1 = TaskService(repo1)

    t1 = service1.create_task("وظیفه پایدار ۱", "توضیح اولیه")
    t2 = service1.create_task("وظیفه پایدار ۲", "توضیح دوم")
    service1.update_task(t1.id, "وظیفه پایدار ۱ - ویرایش‌شده", "توضیح نهایی")
    service1.toggle_task_status(t1.id)
    service1.delete_task(t2.id)
    # بستن کامل نشست اول برای شبیه‌سازی خاموش شدن برنامه
    session1.close()

    # باز کردن یک نشست تازه و خواندن اطلاعات باقی‌مانده از پایگاه‌داده
    session2 = TestingSessionLocal()
    repo2 = SQLiteTaskRepository(session2)
    service2 = TaskService(repo2)
    persisted_tasks = service2.list_tasks()
    session2.close()

    # اطمینان از باقی ماندن دقیقاً همان یک وظیفه همراه با آخرین تغییراتش
    assert len(persisted_tasks) == 1
    assert persisted_tasks[0].title == "وظیفه پایدار ۱ - ویرایش‌شده"
    assert persisted_tasks[0].description == "توضیح نهایی"
    assert persisted_tasks[0].status == "انجام‌شده"
# ==========================================

# ۶. آزمون‌های امنیتی و رگرسیون برای خطاهای برطرف‌شده در فاز دوم {#e74c3c, 61}
# ==========================================
def test_frontend_xss_safety_and_security_headers():
    """آزمون اطمینان از امنیت کد اسکریپت فرانت‌اند در برابر تزریق کد مخرب و بررسی هدرهای امنیتی"""
    # دریافت صفحه اول و بررسی وجود سه هدر امنیتی مهم در پاسخ سرور
    home_res = client.get("/")
    assert home_res.status_code == 200
    assert home_res.headers.get("X-Content-Type-Options") == "nosniff"
    assert home_res.headers.get("X-Frame-Options") == "DENY"
    assert home_res.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"

    # خواندن فایل اسکریپت صفحه و بررسی اینکه هیچ متن ناامنی درون کد صفحه تزریق نشود
    js_res = client.get("/static/js/app.js")
    assert js_res.status_code == 200
    inner_html_assignments = re.findall(r"\.innerHTML\s*=\s*([^\r\n;]+)", js_res.text)
    assert all(val.strip() in ("''", '""') for val in inner_html_assignments), inner_html_assignments

    # ثبت یک متن حاوی تگ مخرب و اطمینان از ذخیره شدن آن صرفاً به صورت متن ساده
    xss_payload = "<img src=x onerror=alert(1)>"
    res = client.post("/api/tasks", json={"title": xss_payload})
    assert res.status_code == 201
    assert res.json()["title"] == xss_payload


def test_deterministic_tiebreaker_sort_order_for_same_timestamp():
    """آزمون حفظ ترتیب قطعی نزولی برای وظایفی که هم‌زمان ثبت می‌شوند"""
    # ایجاد دو وظیفه با تاریخ دقیقاً یکسان و بررسی قرار گرفتن دومی پیش از اولی
    fixed_time = datetime(2026, 12, 9, 12, 0, 0)
    session = TestingSessionLocal()
    repo = SQLiteTaskRepository(session)
    t1 = repo.create(TaskEntity(id=None, title="وظیفه اول هم‌زمان", created_at=fixed_time))
    t2 = repo.create(TaskEntity(id=None, title="وظیفه دوم هم‌زمان", created_at=fixed_time))
    results = repo.get_all()
    session.close()

    assert [item.id for item in results] == [t2.id, t1.id]


def test_sqlite_repository_rollback_on_commit_error():
    """آزمون بازگرداندن تراکنش در هنگام بروز خطای پایگاه‌داده برای سالم ماندن نشست"""
    session = TestingSessionLocal()
    repo = SQLiteTaskRepository(session)
    rollback_called = False
    original_rollback = session.rollback

    # شبیه‌سازی خطا هنگام ثبت نهایی در پایگاه‌داده و رصد فراخوانی تابع بازگردانی تراکنش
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

# ۷. آزمون‌های قابلیت اولویت وظایف و سازگاری مهاجرت پایگاه‌داده (فاز سوم) {#3498db, 143}
# ==========================================
def test_api_create_task_default_priority_medium():
    """آزمون اجباری اول: ثبت وظیفه بدون تغییر اولویت و تایید ذخیره مقدار پیش‌فرض متوسط"""
    # ارسال درخواست ثبت بدون ارسال فیلد اولویت
    res = client.post("/api/tasks", json={"title": "وظیفه با اولویت پیش‌فرض"})
    assert res.status_code == 201
    created = res.json()
    assert created["priority"] == DEFAULT_PRIORITY

    # بررسی مستقیم رکورد ذخیره‌شده درون پایگاه‌داده آزمایشی
    session = TestingSessionLocal()
    repo = SQLiteTaskRepository(session)
    stored = repo.get_by_id(created["id"])
    session.close()
    assert stored is not None
    assert stored.priority == "Medium"

    # تایید نمایش اولویت پیش‌فرض در فهرست وظایف بازگشتی سرور
    tasks = client.get("/api/tasks").json()
    assert len(tasks) == 1
    assert tasks[0]["priority"] == "Medium"


def test_api_update_task_priority_medium_to_high_and_list():
    """آزمون اجباری دوم: تغییر اولویت از متوسط به بالا و تایید ذخیره و نمایش در فهرست"""
    # ایجاد یک وظیفه با اولویت پیش‌فرض متوسط
    create_res = client.post("/api/tasks", json={"title": "آماده‌سازی ارائه فاز سوم"})
    assert create_res.status_code == 201
    task_id = create_res.json()["id"]
    assert create_res.json()["priority"] == "Medium"

    # ویرایش وظیفه و تغییر سطح اولویت آن به بالا
    update_res = client.put(
        f"/api/tasks/{task_id}",
        json={"title": "آماده‌سازی ارائه فاز سوم", "description": "نهایی‌سازی نسخه انتشار", "priority": "High"}
    )
    assert update_res.status_code == 200
    assert update_res.json()["priority"] == "High"

    # اطمینان از ذخیره قطعی مقدار بالا درون پایگاه‌داده
    session = TestingSessionLocal()
    repo = SQLiteTaskRepository(session)
    stored = repo.get_by_id(task_id)
    session.close()
    assert stored is not None
    assert stored.priority == "High"

    # اطمینان از نمایش اولویت جدید در خروجی فهرست وظایف
    list_res = client.get("/api/tasks")
    assert list_res.status_code == 200
    matched = [item for item in list_res.json() if item["id"] == task_id]
    assert len(matched) == 1
    assert matched[0]["priority"] == "High"


def test_api_priority_levels_preservation_and_validation():
    """آزمون ثبت سه سطح مجاز، حفظ اولویت در ویرایش بدون فیلد و رد اولویت‌های نامعتبر"""
    # بررسی پذیرش هر سه سطح مجاز در زمان ایجاد
    for level in VALID_PRIORITIES:
        r = client.post("/api/tasks", json={"title": f"آزمون سطح {level}", "priority": level})
        assert r.status_code == 201
        assert r.json()["priority"] == level

    # ایجاد وظیفه با اولویت بالا و ویرایش عنوان بدون فرستادن اولویت برای اطمینان از حفظ مقدار قبلی
    high_task = client.post("/api/tasks", json={"title": "وظیفه بسیار مهم", "priority": "High"}).json()
    keep_res = client.put(f"/api/tasks/{high_task['id']}", json={"title": "وظیفه بسیار مهم - ویرایش‌شده"})
    assert keep_res.status_code == 200
    assert keep_res.json()["priority"] == "High"

    # رد شدن مقادیر نامعتبر در زمان ایجاد و ویرایش با کد خطای ۴۲۲
    for invalid_val in ("Urgent", "   ", 123, ""):
        if invalid_val != "":
            assert client.post("/api/tasks", json={"title": "عنوان معتبر", "priority": invalid_val}).status_code == 422
        assert client.put(
            f"/api/tasks/{high_task['id']}",
            json={"title": "عنوان معتبر", "priority": invalid_val}
        ).status_code == 422

    # رد شدن مقدار نامعتبر در لایه هسته برنامه
    with pytest.raises(ValueError):
        TaskEntity(id=None, title="عنوان معتبر", priority="Critical")


def test_database_migration_preserves_legacy_tasks_with_medium_priority(tmp_path):
    """آزمون سازگاری ارتقای فایل پایگاه‌داده نسخه قبلی و حفظ داده‌ها با اولویت پیش‌فرض متوسط"""
    # ساخت یک فایل پایگاه‌داده واقعی با ساختار نسخه اول که ستون اولویت را ندارد
    legacy_db_path = tmp_path / "legacy_v1.db"
    legacy_engine = create_engine(
        f"sqlite:///{legacy_db_path}",
        connect_args={"check_same_thread": False},
    )
    with legacy_engine.begin() as conn:
        conn.execute(text("""
            CREATE TABLE tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title VARCHAR(100) NOT NULL,
                description VARCHAR(500),
                status VARCHAR(50) NOT NULL,
                created_at DATETIME NOT NULL
            )
        """))
        conn.execute(text("""
            INSERT INTO tasks (title, description, status, created_at) VALUES
            ('وظیفه قدیمی اول', 'ثبت‌شده در نسخه خط مبنا', 'انجام‌نشده', '2026-12-01 10:00:00'),
            ('وظیفه قدیمی دوم', NULL, 'انجام‌شده', '2026-12-02 12:30:00')
        """))

    # اجرای دو بار تابع مهاجرت برای اطمینان از انجام صحیح در بار اول و تکرارپذیری در بار دوم
    assert run_migrations(legacy_engine) is True
    assert run_migrations(legacy_engine) is False

    # خواندن وظایف قدیمی از طریق مخزن واقعی و اطمینان از حفظ کامل داده‌ها با اولویت متوسط
    LegacySession = sessionmaker(autocommit=False, autoflush=False, bind=legacy_engine)
    session = LegacySession()
    repo = SQLiteTaskRepository(session)
    tasks = repo.get_all()
    assert len(tasks) == 2
    by_title = {t.title: t for t in tasks}
    assert by_title["وظیفه قدیمی اول"].description == "ثبت‌شده در نسخه خط مبنا"
    assert by_title["وظیفه قدیمی اول"].status == "انجام‌نشده"
    assert by_title["وظیفه قدیمی اول"].priority == "Medium"
    assert by_title["وظیفه قدیمی دوم"].description is None
    assert by_title["وظیفه قدیمی دوم"].status == "انجام‌شده"
    assert by_title["وظیفه قدیمی دوم"].priority == "Medium"

    # اطمینان از امکان ثبت وظیفه تازه با اولویت بالا روی همان پایگاه‌داده مهاجرت‌یافته
    new_task = repo.create(TaskEntity(id=None, title="وظیفه پس از ارتقا", priority="High"))
    assert new_task.priority == "High"
    session.close()
    legacy_engine.dispose()


def test_frontend_html_has_priority_controls_and_medium_default():
    """آزمون وجود گزینه‌های انتخاب اولویت در صفحه اصلی و پیش‌فرض بودن گزینه متوسط"""
    res = client.get("/")
    assert res.status_code == 200
    html = res.text
    assert 'name="priority"' in html
    assert 'value="Low"' in html
    assert 'value="Medium"' in html
    assert 'value="High"' in html
    assert re.search(r'id="priority-medium"[^>]*checked', html) is not None
# ==========================================
