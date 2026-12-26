// ۰. شروع اجرای کد پس از لود شدن صفحه و معرفی بخش‌های اصلی صفحه {#2ecc71, 40}
// ==========================================
// صبر می‌کنیم تا کل ساختار صفحه وب کامل بارگذاری شود و سپس کدهای تعاملی را وصل می‌کنیم
document.addEventListener('DOMContentLoaded', () => {
    // تعیین ثابت‌های حداقل و حداکثر حروف مجاز هماهنگ با سرور
    const TITLE_MIN_LENGTH = 3;
    const TITLE_MAX_LENGTH = 100;
    const DESC_MAX_LENGTH = 500;
    const DEFAULT_PRIORITY = 'Medium';

    // تعریف مشخصات ظاهری و متنی سه سطح اولویت وظیفه
    const PRIORITY_OPTIONS = [
        { value: 'Low', label: 'کم (Low)', icon: '🟢', optionClass: 'priority-option-low', badgeClass: 'priority-low' },
        { value: 'Medium', label: 'متوسط (Medium)', icon: '🟡', optionClass: 'priority-option-medium', badgeClass: 'priority-medium' },
        { value: 'High', label: 'بالا (High)', icon: '🔴', optionClass: 'priority-option-high', badgeClass: 'priority-high' }
    ];

    // پیدا کردن اطلاعات نمایشی یک سطح اولویت و بازگرداندن سطح متوسط در حالت پیش‌فرض
    const getPriorityMeta = (priorityValue) => (
        PRIORITY_OPTIONS.find((item) => item.value === priorityValue) || PRIORITY_OPTIONS[1]
    );

    // خواندن گزینه رادیویی انتخاب‌شده برای اولویت درون یک فرم مشخص
    const getSelectedPriority = (rootEl, radioName) => {
        const checked = rootEl.querySelector(`input[name="${radioName}"]:checked`);
        return checked ? checked.value : DEFAULT_PRIORITY;
    };

    // پیدا کردن و نگهداری آدرس اجزای مهم صفحه برای دسترسی سریع در رویدادها
    const taskForm = document.getElementById('task-form');
    const titleInput = document.getElementById('task-title');
    const descInput = document.getElementById('task-desc');
    const titleCounter = document.getElementById('title-counter');
    const descCounter = document.getElementById('desc-counter');
    const submitBtn = document.getElementById('submit-btn');
    const tasksContainer = document.getElementById('tasks-container');
    const taskCountBadge = document.getElementById('task-count-badge');
    const emptyState = document.getElementById('empty-state');
    const loadingState = document.getElementById('loading-state');
    const alertBanner = document.getElementById('alert-banner');
// ==========================================

// ۱. بررسی محدودیت طول، جلوگیری از فاصله خالی و نمایش خطاها به کاربر {#9b59b6, 120}
// ==========================================
    // تبدیل اعداد انگلیسی شمارنده به ارقام فارسی برای ظاهر یکدست
    const toPersianDigits = (value) => String(value).replace(/\d/g, (d) => '۰۱۲۳۴۵۶۷۸۹'[d]);

    // به‌روزرسانی لحظه‌ای شمارنده تعداد حروف و تغییر رنگ آن در نزدیکی یا عبور از سقف
    const updateCharCounter = (el, counterEl, maxLen) => {
        if (!el || !counterEl) return;
        const len = el.value.trim().length;
        counterEl.textContent = `${toPersianDigits(len)} / ${toPersianDigits(maxLen)}`;
        counterEl.classList.toggle('limit-warning', len >= Math.floor(maxLen * 0.85) && len <= maxLen);
        counterEl.classList.toggle('limit-error', len > maxLen);
    };

    // بررسی عنوان تایپ‌شده و برگرداندن متن خطا در صورت خالی، کوتاه یا بیش از حد طولانی بودن
    const getTitleValidationError = (rawValue) => {
        const trimmed = rawValue ? rawValue.trim() : '';
        if (!trimmed) {
            return 'عنوان وظیفه نمی‌تواند خالی یا شامل صرفاً کاراکترهای فاصله باشد.';
        }
        if (trimmed.length < TITLE_MIN_LENGTH) {
            return `عنوان وظیفه باید حداقل ${toPersianDigits(TITLE_MIN_LENGTH)} کاراکتر باشد.`;
        }
        if (trimmed.length > TITLE_MAX_LENGTH) {
            return `عنوان وظیفه نمی‌تواند بیش از ${toPersianDigits(TITLE_MAX_LENGTH)} کاراکتر باشد.`;
        }
        return '';
    };

    // بررسی توضیحات اختیاری؛ اگر خالی بود مجاز است اما فقط فاصله یا بیش از پانصد حرف رد می‌شود
    const getDescriptionValidationError = (rawValue) => {
        if (!rawValue) return '';
        if (!rawValue.trim()) {
            return 'توضیحات نمی‌تواند صرفاً شامل کاراکترهای فاصله (اسپیس) باشد.';
        }
        if (rawValue.trim().length > DESC_MAX_LENGTH) {
            return `توضیحات نمی‌تواند بیش از ${toPersianDigits(DESC_MAX_LENGTH)} کاراکتر باشد.`;
        }
        return '';
    };

    // وصل کردن باکس خطا به ویژگی توضیحی فیلد فقط زمانی که فیلد واقعاً نامعتبر باشد
    const linkError = (el, shown) => {
        const errorId = el.dataset.error;
        if (!errorId) return;
        const ids = (el.getAttribute('aria-describedby') || '')
            .split(/\s+/)
            .filter((id) => id && id !== errorId);
        if (shown) ids.push(errorId);
        if (ids.length) el.setAttribute('aria-describedby', ids.join(' '));
        else el.removeAttribute('aria-describedby');
    };

    // اعمال هم‌زمان پیام خطای دقیق، رنگ قرمز کادر و وضعیت خوانا برای صفحه‌خوان‌ها
    const validateControl = (el, type, showVisualError = false, errorTextEl = null) => {
        if (!el) return true;
        const errorMsg = type === 'title'
            ? getTitleValidationError(el.value)
            : getDescriptionValidationError(el.value);

        // ثبت وضعیت اعتبار مستقیم در مرورگر تا در زمان فاصله خالی هم کادر به اشتباه سبز نشود
        el.setCustomValidity(errorMsg);
        const isInvalid = Boolean(errorMsg);

        // قرار دادن متن خطای دقیق درون کادر هشدار زیر همان فیلد
        if (errorTextEl && errorMsg) {
            errorTextEl.textContent = errorMsg;
        }

        // اگر باید خطا نمایش داده شود کادر و متن هشدار فعال می‌شوند
        if (showVisualError) {
            el.classList.toggle('user-invalid-fallback', isInvalid);
            el.setAttribute('aria-invalid', isInvalid ? 'true' : 'false');
            linkError(el, isInvalid);
        } else if (!isInvalid) {
            // به محض اصلاح متن توسط کاربر، ظاهر قرمز و هشدار خطا پاک می‌شوند
            el.classList.remove('user-invalid-fallback');
            el.setAttribute('aria-invalid', 'false');
            linkError(el, false);
        }
        return !isInvalid;
    };

    // وصل کردن رویدادهای تایپ و خروج از کادر برای هر دو فیلد عنوان و توضیحات
    const bindValidationHandlers = (titleEl, titleErrTextEl, titleCounterEl, descEl, descErrTextEl, descCounterEl) => {
        // نمایش مقدار اولیه شمارنده‌ها هنگام باز شدن فرم
        updateCharCounter(titleEl, titleCounterEl, TITLE_MAX_LENGTH);
        updateCharCounter(descEl, descCounterEl, DESC_MAX_LENGTH);

        // هنگام تایپ کردن در کادر عنوان، شمارنده به‌روز شده و در صورت خطای قبلی فوراً بررسی می‌شود
        titleEl.addEventListener('input', () => {
            updateCharCounter(titleEl, titleCounterEl, TITLE_MAX_LENGTH);
            const hasActiveError = titleEl.getAttribute('aria-invalid') === 'true' || titleEl.matches(':user-invalid');
            validateControl(titleEl, 'title', hasActiveError, titleErrTextEl);
        });
        // وقتی کاربر کادر عنوان را ترک می‌کند بررسی کامل انجام و در صورت اشتباه خطا نشان داده می‌شود
        titleEl.addEventListener('blur', () => {
            if (titleEl.value.length > 0 || titleEl.matches(':user-invalid')) {
                validateControl(titleEl, 'title', true, titleErrTextEl);
            }
        });

        // هنگام تایپ در توضیحات، شمارنده به‌روز شده و وضعیت خطای قبلی کنترل می‌شود
        descEl.addEventListener('input', () => {
            updateCharCounter(descEl, descCounterEl, DESC_MAX_LENGTH);
            const hasActiveError = descEl.getAttribute('aria-invalid') === 'true' || descEl.matches(':user-invalid');
            validateControl(descEl, 'desc', hasActiveError, descErrTextEl);
        });
        // هنگام خروج از کادر توضیحات، در صورت وارد شدن صرفاً فاصله یا طول زیاد خطا نمایش می‌یابد
        descEl.addEventListener('blur', () => {
            if (descEl.value.length > 0 || descEl.matches(':user-invalid')) {
                validateControl(descEl, 'desc', true, descErrTextEl);
            }
        });
    };

    // فعال‌سازی اعتبارسنجی لحظه‌ای روی فرم اصلی بالای صفحه
    const mainTitleErrorText = document.getElementById('title-error-text');
    const mainDescErrorText = document.getElementById('desc-error-text');
    bindValidationHandlers(titleInput, mainTitleErrorText, titleCounter, descInput, mainDescErrorText, descCounter);
// ==========================================

// ۲. توابع کمکی نمایش اعلان‌ها، خواندن پیام خطای سرور، ساخت ایمن متن و تاریخ شمسی {#3498db, 57}
// ==========================================
    let alertTimeout = null;
    // نمایش نوار پیام سبز موفقیت یا قرمز خطا به مدت پنج ثانیه بالای فهرست وظایف
    const showAlert = (message, type = 'success') => {
        // لغو تایمر پیام قبلی تا پیام جدید زودتر از موعد پاک نشود
        if (alertTimeout) clearTimeout(alertTimeout);
        alertBanner.className = `alert-banner ${type}`;
        alertBanner.textContent = message;
        alertBanner.scrollIntoView({ behavior: 'smooth', block: 'nearest' });

        alertTimeout = setTimeout(() => {
            alertBanner.className = 'alert-banner';
            alertBanner.textContent = '';
        }, 5000);
    };

    // تبدیل پیام خطای دریافتی از سرور به یک جمله فارسی خوانا به جای متن خام فنی
    const extractApiErrorMessage = (errData, fallbackMsg) => {
        const detail = errData?.detail;
        if (!detail) return fallbackMsg;
        if (typeof detail === 'string') return detail;
        if (Array.isArray(detail) && detail.length > 0) {
            const firstMsg = detail[0]?.msg;
            if (typeof firstMsg === 'string') {
                return firstMsg.replace(/^Value error,\s*/i, '');
            }
        }
        return fallbackMsg;
    };

    // قرار دادن متن روی دکمه‌ها با روش ایمن متنی تا هیچ کد مخربی نتواند اجرا شود
    const setButtonContentSafe = (btn, visibleLabel, hiddenLabelText) => {
        btn.replaceChildren(document.createTextNode(`${visibleLabel} `));
        const srSpan = document.createElement('span');
        srSpan.className = 'visually-hidden';
        srSpan.textContent = hiddenLabelText;
        btn.appendChild(srSpan);
    };

    // تبدیل تاریخ و ساعت جهانی دریافت‌شده از سرور به تاریخ و ساعت شمسی دقیق ایران
    const formatDateTime = (isoDateStr) => {
        try {
            // اگر انتهای تاریخ برچسب منطقه زمانی نداشت، به صورت خودکار نشانه ساعت جهانی اضافه می‌شود
            const normalizedIso = /(Z|[+-]\d{2}:\d{2})$/.test(isoDateStr) ? isoDateStr : `${isoDateStr}Z`;
            const date = new Date(normalizedIso);
            return new Intl.DateTimeFormat('fa-IR', {
                year: 'numeric',
                month: 'long',
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            }).format(date);
        } catch {
            return isoDateStr;
        }
    };
// ==========================================

// ۳. دریافت فهرست تمام وظایف از سرور برای نمایش در صفحه {#1abc9c, 24}
// ==========================================
    const fetchTasks = async () => {
        // نمایش چرخانک بارگذاری و پنهان کردن حالت خالی تا دریافت پاسخ سرور
        loadingState.classList.remove('hidden');
        emptyState.classList.add('hidden');
        tasksContainer.innerHTML = '';

        try {
            // ارسال درخواست دریافت فهرست وظایف به سرور
            const response = await fetch('/api/tasks');
            if (!response.ok) {
                throw new Error('خطا در دریافت لیست وظایف از سرور');
            }
            // تبدیل بسته داده دریافتی به آرایه‌ای از وظایف و رسم کارت‌های آن‌ها
            const tasks = await response.json();
            renderTasks(tasks);
        } catch (err) {
            showAlert(err.message || 'خطایی در برقراری ارتباط با سرور رخ داد.', 'error');
        } finally {
            // مخفی کردن چرخانک بارگذاری چه عملیات موفق باشد و چه خطا بدهد
            loadingState.classList.add('hidden');
        }
    };
// ==========================================

// ۴. ارسال درخواست‌های تغییر وضعیت، ویرایش و حذف وظیفه به سرور {#f1c40f, 73}
// ==========================================
    // ارسال درخواست تغییر وضعیت انجام کار به صورت رفت و برگشتی به سرور
    const handleToggleStatus = async (task, btnEl) => {
        // غیرفعال کردن موقت دکمه برای جلوگیری از کلیک پشت‌سرهم کاربر
        btnEl.disabled = true;
        try {
            const response = await fetch(`/api/tasks/${task.id}/toggle`, {
                method: 'PATCH',
                headers: { 'Accept': 'application/json' }
            });
            if (!response.ok) {
                const errData = await response.json().catch(() => ({}));
                throw new Error(extractApiErrorMessage(errData, 'خطا در تغییر وضعیت وظیفه.'));
            }
            const updated = await response.json();
            showAlert(`وضعیت وظیفه «${updated.title}» به «${updated.status}» تغییر یافت.`, 'success');
            // بارگذاری مجدد فهرست برای نمایش ظاهر به‌روزشده کارت
            await fetchTasks();
        } catch (err) {
            showAlert(err.message || 'خطا در تغییر وضعیت وظیفه', 'error');
            await fetchTasks();
        }
    };

    // ارسال عنوان، توضیحات و اولویت ویرایش‌شده به سرور جهت ذخیره در پایگاه‌داده
    const handleUpdateTask = async (taskId, newTitle, newDesc, newPriority, submitBtnEl) => {
        submitBtnEl.disabled = true;
        try {
            const response = await fetch(`/api/tasks/${taskId}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify({
                    title: newTitle,
                    description: newDesc,
                    priority: newPriority
                })
            });
            if (!response.ok) {
                const errData = await response.json().catch(() => ({}));
                throw new Error(extractApiErrorMessage(errData, 'ویرایش وظیفه با خطا مواجه شد.'));
            }
            const updated = await response.json();
            showAlert(`وظیفه #${updated.id} («${updated.title}») با موفقیت ویرایش شد.`, 'success');
            await fetchTasks();
        } catch (err) {
            showAlert(err.message || 'خطا در ویرایش وظیفه', 'error');
            submitBtnEl.disabled = false;
        }
    };

    // ارسال دستور حذف دائمی وظیفه به سرور و تازه‌سازی لیست
    const handleDeleteTask = async (task, confirmBtnEl) => {
        confirmBtnEl.disabled = true;
        try {
            const response = await fetch(`/api/tasks/${task.id}`, {
                method: 'DELETE',
                headers: { 'Accept': 'application/json' }
            });
            if (!response.ok) {
                const errData = await response.json().catch(() => ({}));
                throw new Error(extractApiErrorMessage(errData, 'حذف وظیفه با خطا مواجه شد.'));
            }
            showAlert(`وظیفه «${task.title}» با موفقیت از پایگاه داده حذف شد.`, 'success');
            await fetchTasks();
        } catch (err) {
            showAlert(err.message || 'خطا در حذف وظیفه', 'error');
            await fetchTasks();
        }
    };
// ==========================================

// ۵. ساخت فرم ویرایش درجا در داخل خود کارت هنگام زدن دکمه ویرایش {#9b59b6, 214}
// ==========================================
    const openInlineEdit = (task, taskCard) => {
        // خالی کردن محتوای نمایشی کارت تا جای آن فرم ویرایش ساخته شود
        taskCard.innerHTML = '';

        // ساخت عنصر فرم ویرایش درجا بدون پاپ‌آپ مزاحم مرورگر
        const editForm = document.createElement('form');
        editForm.className = 'inline-edit-form';
        editForm.noValidate = true;

        // ساخت بخش عنوان جدید شامل برچسب، شمارنده زنده، کادر ورودی و باکس خطا
        const titleGroup = document.createElement('div');
        titleGroup.className = 'form-group';

        const titleLabelRow = document.createElement('div');
        titleLabelRow.className = 'label-row';

        const titleLabel = document.createElement('label');
        titleLabel.className = 'form-label';
        titleLabel.htmlFor = `edit-title-${task.id}`;
        const requiredStar = document.createElement('span');
        requiredStar.className = 'required-star';
        requiredStar.setAttribute('aria-hidden', 'true');
        requiredStar.textContent = '*';
        titleLabel.appendChild(document.createTextNode(`ویرایش عنوان وظیفه #${task.id} `));
        titleLabel.appendChild(requiredStar);

        const editTitleCounter = document.createElement('span');
        editTitleCounter.className = 'char-counter';

        titleLabelRow.appendChild(titleLabel);
        titleLabelRow.appendChild(editTitleCounter);

        const titleHint = document.createElement('div');
        titleHint.id = `edit-hint-${task.id}`;
        titleHint.className = 'hint-text';
        titleHint.textContent = 'عنوان جدید الزامی است (حداقل ۳ و حداکثر ۱۰۰ کاراکتر، بدون فاصله خالی).';

        const editTitleInput = document.createElement('input');
        editTitleInput.type = 'text';
        editTitleInput.id = `edit-title-${task.id}`;
        editTitleInput.className = 'form-input';
        editTitleInput.required = true;
        editTitleInput.minLength = TITLE_MIN_LENGTH;
        editTitleInput.maxLength = TITLE_MAX_LENGTH;
        // پر کردن کادر ویرایش با عنوان فعلی وظیفه
        editTitleInput.value = task.title;
        editTitleInput.setAttribute('aria-invalid', 'false');
        editTitleInput.setAttribute('aria-describedby', `edit-hint-${task.id}`);
        editTitleInput.dataset.error = `edit-error-${task.id}`;

        const titleError = document.createElement('div');
        titleError.id = `edit-error-${task.id}`;
        titleError.className = 'error-msg';
        const titleErrorIcon = document.createElement('span');
        titleErrorIcon.className = 'error-icon';
        titleErrorIcon.setAttribute('role', 'img');
        titleErrorIcon.setAttribute('aria-label', 'خطا');
        titleErrorIcon.textContent = '⚠️';
        const titleErrorText = document.createElement('span');
        titleErrorText.textContent = 'عنوان جدید وظیفه معتبر نیست.';
        titleError.appendChild(titleErrorIcon);
        titleError.appendChild(titleErrorText);

        titleGroup.appendChild(titleLabelRow);
        titleGroup.appendChild(titleHint);
        titleGroup.appendChild(editTitleInput);
        titleGroup.appendChild(titleError);

        // ساخت بخش توضیحات جدید شامل برچسب، شمارنده زنده، کادر چندخطی و باکس خطا
        const descGroup = document.createElement('div');
        descGroup.className = 'form-group';

        const descLabelRow = document.createElement('div');
        descLabelRow.className = 'label-row';

        const descLabel = document.createElement('label');
        descLabel.className = 'form-label';
        descLabel.htmlFor = `edit-desc-${task.id}`;
        descLabel.textContent = 'ویرایش توضیحات (اختیاری)';

        const editDescCounter = document.createElement('span');
        editDescCounter.className = 'char-counter';

        descLabelRow.appendChild(descLabel);
        descLabelRow.appendChild(editDescCounter);

        const descHint = document.createElement('div');
        descHint.id = `edit-desc-hint-${task.id}`;
        descHint.className = 'hint-text';
        descHint.textContent = 'حداکثر ۵۰۰ کاراکتر؛ نمی‌تواند صرفاً شامل فاصله (اسپیس) باشد.';

        const editDescInput = document.createElement('textarea');
        editDescInput.id = `edit-desc-${task.id}`;
        editDescInput.className = 'form-textarea';
        editDescInput.rows = 2;
        editDescInput.maxLength = DESC_MAX_LENGTH;
        // پر کردن کادر توضیحات با مقدار فعلی یا متن خالی در صورت نبود توضیح
        editDescInput.value = task.description || '';
        editDescInput.setAttribute('aria-invalid', 'false');
        editDescInput.setAttribute('aria-describedby', `edit-desc-hint-${task.id}`);
        editDescInput.dataset.error = `edit-desc-error-${task.id}`;

        const descError = document.createElement('div');
        descError.id = `edit-desc-error-${task.id}`;
        descError.className = 'error-msg';
        const descErrorIcon = document.createElement('span');
        descErrorIcon.className = 'error-icon';
        descErrorIcon.setAttribute('role', 'img');
        descErrorIcon.setAttribute('aria-label', 'خطا');
        descErrorIcon.textContent = '⚠️';
        const descErrorText = document.createElement('span');
        descErrorText.textContent = 'توضیحات نمی‌تواند صرفاً شامل کاراکترهای فاصله باشد.';
        descError.appendChild(descErrorIcon);
        descError.appendChild(descErrorText);

        descGroup.appendChild(descLabelRow);
        descGroup.appendChild(descHint);
        descGroup.appendChild(editDescInput);
        descGroup.appendChild(descError);

        // ساخت گروه رادیویی انتخاب اولویت جدید درون فرم ویرایش درجا
        const priorityFieldset = document.createElement('fieldset');
        priorityFieldset.className = 'form-group priority-fieldset inline-priority-fieldset';
        const priorityLegend = document.createElement('legend');
        priorityLegend.className = 'form-label';
        priorityLegend.textContent = 'ویرایش اولویت وظیفه';
        priorityFieldset.appendChild(priorityLegend);

        const priorityOptionsWrap = document.createElement('div');
        priorityOptionsWrap.className = 'priority-options';
        const editRadioName = `edit-priority-${task.id}`;
        const currentPriority = getPriorityMeta(task.priority).value;

        PRIORITY_OPTIONS.forEach((opt) => {
            const radioId = `edit-priority-${task.id}-${opt.value.toLowerCase()}`;
            const radio = document.createElement('input');
            radio.type = 'radio';
            radio.id = radioId;
            radio.name = editRadioName;
            radio.value = opt.value;
            radio.className = 'priority-radio visually-hidden';
            radio.checked = opt.value === currentPriority;

            const label = document.createElement('label');
            label.htmlFor = radioId;
            label.className = `priority-option ${opt.optionClass}`;

            const iconSpan = document.createElement('span');
            iconSpan.setAttribute('aria-hidden', 'true');
            iconSpan.textContent = opt.icon;
            const textSpan = document.createElement('span');
            textSpan.textContent = opt.label;

            label.appendChild(iconSpan);
            label.appendChild(textSpan);
            priorityOptionsWrap.appendChild(radio);
            priorityOptionsWrap.appendChild(label);
        });
        priorityFieldset.appendChild(priorityOptionsWrap);

        // فعال کردن اعتبارسنجی لحظه‌ای و شمارنده‌ها روی کادرهای ویرایش درجا
        bindValidationHandlers(editTitleInput, titleErrorText, editTitleCounter, editDescInput, descErrorText, editDescCounter);

        // ساخت دکمه‌های ذخیره تغییرات و انصراف در پایین فرم ویرایش
        const actionsDiv = document.createElement('div');
        actionsDiv.className = 'inline-edit-actions';

        const saveBtn = document.createElement('button');
        saveBtn.type = 'submit';
        saveBtn.className = 'btn-action btn-edit';
        saveBtn.textContent = '💾 ذخیره تغییرات';

        const cancelBtn = document.createElement('button');
        cancelBtn.type = 'button';
        cancelBtn.className = 'btn-action';
        cancelBtn.textContent = 'انصراف';
        // در صورت انصراف، فهرست وظایف دوباره رسم می‌شود و کارت به حالت عادی برمی‌گردد
        cancelBtn.addEventListener('click', () => fetchTasks());

        actionsDiv.appendChild(saveBtn);
        actionsDiv.appendChild(cancelBtn);

        editForm.appendChild(titleGroup);
        editForm.appendChild(descGroup);
        editForm.appendChild(priorityFieldset);
        editForm.appendChild(actionsDiv);

        // بررسی قوانین اعتبارسنجی در لحظه زدن دکمه ذخیره تغییرات
        editForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const isTitleValid = validateControl(editTitleInput, 'title', true, titleErrorText);
            const isDescValid = validateControl(editDescInput, 'desc', true, descErrorText);
            if (!isTitleValid) {
                editTitleInput.focus();
                showAlert(getTitleValidationError(editTitleInput.value), 'error');
                return;
            }
            if (!isDescValid) {
                editDescInput.focus();
                showAlert(getDescriptionValidationError(editDescInput.value), 'error');
                return;
            }
            const cleanedTitle = editTitleInput.value.trim();
            const cleanedDesc = editDescInput.value ? editDescInput.value.trim() : null;
            const selectedPriority = getSelectedPriority(editForm, editRadioName);
            await handleUpdateTask(task.id, cleanedTitle, cleanedDesc, selectedPriority, saveBtn);
        });

        taskCard.appendChild(editForm);
        // بردن خودکار مکان‌نما به داخل کادر عنوان جدید برای شروع فوری ویرایش
        editTitleInput.focus();
    };
// ==========================================

// ۶. ساخت ایمن کارت وظایف و دکمه‌های تغییر وضعیت، ویرایش و حذف {#e67e22, 163}
// ==========================================
    const renderTasks = (tasks) => {
        // به‌روزرسانی عدد نمایش‌داده‌شده در نشان تعداد کل وظایف
        taskCountBadge.textContent = `${tasks.length} وظیفه`;

        // اگر هیچ وظیفه‌ای ثبت نشده باشد پیام راهنمای لیست خالی نمایش داده می‌شود
        if (!tasks || tasks.length === 0) {
            emptyState.classList.remove('hidden');
            tasksContainer.innerHTML = '';
            return;
        }

        emptyState.classList.add('hidden');
        tasksContainer.innerHTML = '';

        // ساخت یک کارت جداگانه برای هر وظیفه موجود در فهرست
        tasks.forEach(task => {
            const isDone = task.status === 'انجام‌شده';
            const taskCard = document.createElement('article');
            // اگر وضعیت انجام‌شده باشد کلاس تکمیل‌شده برای تغییر رنگ و خط روی عنوان اضافه می‌شود
            taskCard.className = `task-item${isDone ? ' completed' : ''}`;

            // ساخت ردیف بالای کارت شامل شماره یکتا، عنوان وظیفه و نشان وضعیت
            const header = document.createElement('div');
            header.className = 'task-item-header';

            const titleWrap = document.createElement('div');
            titleWrap.className = 'task-item-title-wrap';

            const idSpan = document.createElement('span');
            idSpan.className = 'task-id';
            idSpan.textContent = `#${task.id}`;

            // استفاده از متن ساده برای جلوگیری کامل از اجرای هرگونه کد مخرب داخل عنوان
            const titleHeading = document.createElement('h3');
            titleHeading.className = 'task-item-title';
            titleHeading.textContent = task.title;

            titleWrap.appendChild(idSpan);
            titleWrap.appendChild(titleHeading);

            const badgesWrap = document.createElement('div');
            badgesWrap.className = 'task-badges';

            // ساخت نشان ایمن اولویت وظیفه همراه با آیکون و برچسب متنی
            const priorityMeta = getPriorityMeta(task.priority);
            const priorityBadge = document.createElement('span');
            priorityBadge.className = `task-priority-badge ${priorityMeta.badgeClass}`;
            const priorityIcon = document.createElement('span');
            priorityIcon.setAttribute('aria-hidden', 'true');
            priorityIcon.textContent = priorityMeta.icon;
            const priorityText = document.createElement('span');
            priorityText.textContent = `اولویت: ${priorityMeta.label}`;
            priorityBadge.appendChild(priorityIcon);
            priorityBadge.appendChild(priorityText);

            const statusBadge = document.createElement('span');
            statusBadge.className = `task-status-badge${isDone ? ' status-done' : ''}`;
            statusBadge.textContent = task.status;

            badgesWrap.appendChild(priorityBadge);
            badgesWrap.appendChild(statusBadge);

            header.appendChild(titleWrap);
            header.appendChild(badgesWrap);
            taskCard.appendChild(header);

            // اگر وظیفه توضیحات داشت، پاراگراف توضیحات به صورت متن ایمن به کارت اضافه می‌شود
            if (task.description && task.description.trim()) {
                const descP = document.createElement('p');
                descP.className = 'task-item-desc';
                descP.textContent = task.description;
                taskCard.appendChild(descP);
            }

            // ساخت ردیف پایین کارت شامل ساعت شمسی و دکمه‌های عملیاتی
            const footer = document.createElement('div');
            footer.className = 'task-item-footer';

            const dateSpan = document.createElement('span');
            dateSpan.className = 'task-date';
            const clockIcon = document.createElement('span');
            clockIcon.setAttribute('aria-hidden', 'true');
            clockIcon.textContent = '🕒';
            const dateTextSpan = document.createElement('span');
            dateTextSpan.textContent = `زمان ثبت: ${formatDateTime(task.created_at)}`;
            dateSpan.appendChild(clockIcon);
            dateSpan.appendChild(document.createTextNode(' '));
            dateSpan.appendChild(dateTextSpan);

            // ساخت دکمه‌های تغییر وضعیت، ویرایش و حذف بدون تزریق مستقیم کد صفحه
            const actionsWrap = document.createElement('div');
            actionsWrap.className = 'task-actions';

            // دکمه تغییر وضعیت بین انجام‌نشده و انجام‌شده
            const toggleBtn = document.createElement('button');
            toggleBtn.type = 'button';
            toggleBtn.className = 'btn-action btn-toggle';
            toggleBtn.setAttribute('aria-pressed', isDone ? 'true' : 'false');
            setButtonContentSafe(toggleBtn, isDone ? '↩️ بازگردانی' : '✅ انجام شد', `وظیفه ${task.title}`);
            toggleBtn.addEventListener('click', () => handleToggleStatus(task, toggleBtn));

            // دکمه باز کردن فرم ویرایش درجا
            const editBtn = document.createElement('button');
            editBtn.type = 'button';
            editBtn.className = 'btn-action btn-edit';
            setButtonContentSafe(editBtn, '✏️ ویرایش', `وظیفه ${task.title}`);
            editBtn.addEventListener('click', () => openInlineEdit(task, taskCard));

            // دکمه حذف که ابتدا کادر تایید سریع داخل همان کارت باز می‌کند
            const deleteWrap = document.createElement('span');
            const deleteBtn = document.createElement('button');
            deleteBtn.type = 'button';
            deleteBtn.className = 'btn-action btn-delete';
            setButtonContentSafe(deleteBtn, '🗑️ حذف', `وظیفه ${task.title}`);

            // با کلیک روی حذف، دکمه‌های تایید حذف و لغو به جای آن ظاهر می‌شوند
            deleteBtn.addEventListener('click', () => {
                deleteWrap.innerHTML = '';
                const confirmGroup = document.createElement('span');
                confirmGroup.className = 'delete-confirm-group';

                const labelSpan = document.createElement('span');
                labelSpan.className = 'delete-confirm-label';
                labelSpan.textContent = 'حذف شود؟';

                const yesBtn = document.createElement('button');
                yesBtn.type = 'button';
                yesBtn.className = 'btn-action btn-confirm-danger';
                setButtonContentSafe(yesBtn, 'تایید حذف', `وظیفه ${task.title}`);
                yesBtn.addEventListener('click', () => handleDeleteTask(task, yesBtn));

                const noBtn = document.createElement('button');
                noBtn.type = 'button';
                noBtn.className = 'btn-action';
                noBtn.textContent = 'لغو';
                // اگر کاربر لغو را زد، دوباره همان دکمه حذف قبلی نمایش داده می‌شود
                noBtn.addEventListener('click', () => {
                    deleteWrap.innerHTML = '';
                    deleteWrap.appendChild(deleteBtn);
                    deleteBtn.focus();
                });

                confirmGroup.appendChild(labelSpan);
                confirmGroup.appendChild(yesBtn);
                confirmGroup.appendChild(noBtn);
                deleteWrap.appendChild(confirmGroup);
                yesBtn.focus();
            });

            deleteWrap.appendChild(deleteBtn);
            actionsWrap.appendChild(toggleBtn);
            actionsWrap.appendChild(editBtn);
            actionsWrap.appendChild(deleteWrap);

            footer.appendChild(dateSpan);
            footer.appendChild(actionsWrap);
            taskCard.appendChild(footer);

            tasksContainer.appendChild(taskCard);
        });
    };
// ==========================================

// ۷. کنترل ارسال فرم ایجاد وظیفه جدید و ذخیره در سرور {#e74c3c, 74}
// ==========================================
    taskForm.addEventListener('submit', async (e) => {
        // جلوگیری از بارگذاری دوباره کل صفحه هنگام زدن دکمه ثبت
        e.preventDefault();

        // بررسی نهایی عنوان و توضیحات پیش از فرستادن درخواست به سرور
        const isTitleValid = validateControl(titleInput, 'title', true, mainTitleErrorText);
        const isDescValid = validateControl(descInput, 'desc', true, mainDescErrorText);

        // اگر عنوان نامعتبر بود، نشانگر داخل کادر عنوان رفته و پیام خطا نمایش داده می‌شود
        if (!isTitleValid) {
            titleInput.focus();
            showAlert(getTitleValidationError(titleInput.value), 'error');
            return;
        }
        // اگر توضیحات نامعتبر بود، نشانگر داخل کادر توضیحات رفته و ارسال متوقف می‌شود
        if (!isDescValid) {
            descInput.focus();
            showAlert(getDescriptionValidationError(descInput.value), 'error');
            return;
        }

        // آماده‌سازی بسته اطلاعات تمیز شامل اولویت انتخاب‌شده برای ارسال به سرور
        const payload = {
            title: titleInput.value.trim(),
            description: descInput.value ? descInput.value.trim() : null,
            priority: getSelectedPriority(taskForm, 'priority')
        };

        // قفل کردن دکمه ثبت و نمایش چرخانک تا کاربر دوباره اشتباهی کلیک نکند
        submitBtn.disabled = true;
        submitBtn.classList.add('loading');

        try {
            // فرستادن درخواست ثبت وظیفه جدید به سرور
            const response = await fetch('/api/tasks', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                const errData = await response.json().catch(() => ({}));
                throw new Error(extractApiErrorMessage(errData, 'ثبت وظیفه با خطا مواجه شد.'));
            }

            // نمایش پیام موفقیت، خالی کردن فرم، صفر کردن شمارنده‌ها و دریافت لیست تازه
            const createdTask = await response.json();
            showAlert(`وظیفه «${createdTask.title}» با موفقیت ذخیره شد.`, 'success');

            taskForm.reset();
            validateControl(titleInput, 'title', false, mainTitleErrorText);
            validateControl(descInput, 'desc', false, mainDescErrorText);
            updateCharCounter(titleInput, titleCounter, TITLE_MAX_LENGTH);
            updateCharCounter(descInput, descCounter, DESC_MAX_LENGTH);

            await fetchTasks();

        } catch (err) {
            showAlert(err.message || 'خطا در ثبت وظیفه در سرور', 'error');
        } finally {
            // آزاد کردن دکمه ثبت و پنهان کردن چرخانک پس از اتمام عملیات
            submitBtn.disabled = false;
            submitBtn.classList.remove('loading');
        }
    });

    // بارگذاری خودکار فهرست وظایف به محض باز شدن صفحه توسط کاربر
    fetchTasks();
});
// ==========================================
