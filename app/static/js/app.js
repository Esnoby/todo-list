// ۰. مقداردهی اولیه عناصر DOM، ثابت‌های طول و انتخابگرهای صفحه {#2ecc71, 19}
// ==========================================
document.addEventListener('DOMContentLoaded', () => {
    const TITLE_MIN_LENGTH = 3;
    const TITLE_MAX_LENGTH = 100;
    const DESC_MAX_LENGTH = 500;

    // کش کردن مراجع عناصر صفحه: جلوگیری از پیمایش تکراری درخت DOM در رویدادها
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

// ۱. اعتبارسنجی یکپارچه طول کاراکترها، جلوگیری از اسپیس خالی و همگام‌سازی ARIA {#9b59b6, 108}
// ==========================================
    // ۱.۱. توابع کمکی ارقام فارسی، شمارنده و بررسی قوانین طول و فاصله {#3498db, 35}
    const toPersianDigits = (value) => String(value).replace(/\d/g, (d) => '۰۱۲۳۴۵۶۷۸۹'[d]);

    const updateCharCounter = (el, counterEl, maxLen) => {
        if (!el || !counterEl) return;
        const len = el.value.trim().length;
        counterEl.textContent = `${toPersianDigits(len)} / ${toPersianDigits(maxLen)}`;
        counterEl.classList.toggle('limit-warning', len >= Math.floor(maxLen * 0.85) && len <= maxLen);
        counterEl.classList.toggle('limit-error', len > maxLen);
    };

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

    // ۱.۲. توابع اتصال پیام خطا و همگام‌سازی ویژگی‌های ARIA {#f1c40f, 38}
    // اتصال پویا شناسه پیام خطا به aria-describedby تنها در زمان نامعتبر بودن فیلد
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

    // به‌روزرسانی همزمان اعتبارسنجی بومی مرورگر، پیام خطای دقیق و وضعیت صفحه‌خوان‌ها
    const validateControl = (el, type, showVisualError = false, errorTextEl = null) => {
        if (!el) return true;
        const errorMsg = type === 'title'
            ? getTitleValidationError(el.value)
            : getDescriptionValidationError(el.value);

        el.setCustomValidity(errorMsg);
        const isInvalid = Boolean(errorMsg);

        if (errorTextEl && errorMsg) {
            errorTextEl.textContent = errorMsg;
        }

        if (showVisualError) {
            el.classList.toggle('user-invalid-fallback', isInvalid);
            el.setAttribute('aria-invalid', isInvalid ? 'true' : 'false');
            linkError(el, isInvalid);
        } else if (!isInvalid) {
            el.classList.remove('user-invalid-fallback');
            el.setAttribute('aria-invalid', 'false');
            linkError(el, false);
        }
        return !isInvalid;
    };

    // ۱.۳. اتصال رویدادهای اعتبارسنجی بلادرنگ به فیلدهای فرم {#e67e22, 30}
    const bindValidationHandlers = (titleEl, titleErrTextEl, titleCounterEl, descEl, descErrTextEl, descCounterEl) => {
        updateCharCounter(titleEl, titleCounterEl, TITLE_MAX_LENGTH);
        updateCharCounter(descEl, descCounterEl, DESC_MAX_LENGTH);

        titleEl.addEventListener('input', () => {
            updateCharCounter(titleEl, titleCounterEl, TITLE_MAX_LENGTH);
            const hasActiveError = titleEl.getAttribute('aria-invalid') === 'true' || titleEl.matches(':user-invalid');
            validateControl(titleEl, 'title', hasActiveError, titleErrTextEl);
        });
        titleEl.addEventListener('blur', () => {
            if (titleEl.value.length > 0 || titleEl.matches(':user-invalid')) {
                validateControl(titleEl, 'title', true, titleErrTextEl);
            }
        });

        descEl.addEventListener('input', () => {
            updateCharCounter(descEl, descCounterEl, DESC_MAX_LENGTH);
            const hasActiveError = descEl.getAttribute('aria-invalid') === 'true' || descEl.matches(':user-invalid');
            validateControl(descEl, 'desc', hasActiveError, descErrTextEl);
        });
        descEl.addEventListener('blur', () => {
            if (descEl.value.length > 0 || descEl.matches(':user-invalid')) {
                validateControl(descEl, 'desc', true, descErrTextEl);
            }
        });
    };

    const mainTitleErrorText = document.getElementById('title-error-text');
    const mainDescErrorText = document.getElementById('desc-error-text');
    bindValidationHandlers(titleInput, mainTitleErrorText, titleCounter, descInput, mainDescErrorText, descCounter);
// ==========================================

// ۲. توابع کمکی نمایش اعلان‌ها، استخراج خطای API، ساخت ایمن دکمه و تاریخ شمسی {#3498db, 57}
// ==========================================
    // ۲.۱. مدیریت بنر اعلان‌ها و استخراج خوانای خطای API {#9b59b6, 28}
    let alertTimeout = null;
    const showAlert = (message, type = 'success') => {
        // جلوگیری از تداخل تایمرهای قبلی: پاک‌سازی تایمر فعال پیش از نمایش پیام جدید
        if (alertTimeout) clearTimeout(alertTimeout);
        alertBanner.className = `alert-banner ${type}`;
        alertBanner.textContent = message;
        alertBanner.scrollIntoView({ behavior: 'smooth', block: 'nearest' });

        alertTimeout = setTimeout(() => {
            alertBanner.className = 'alert-banner';
            alertBanner.textContent = '';
        }, 5000);
    };

    // استخراج خوانای خطای API بدون نمایش JSON خام به کاربر (رفع DEF-04)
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

    // ۲.۲. ساخت ایمن دکمه‌ها بدون تزریق HTML و فرمت تاریخ UTC شمسی {#1abc9c, 25}
    // ساخت ایمن متن دکمه همراه با متن کمکی صفحه‌خوان با textContent جهت پیشگیری کامل از XSS (رفع DEF-01)
    const setButtonContentSafe = (btn, visibleLabel, hiddenLabelText) => {
        btn.replaceChildren(document.createTextNode(`${visibleLabel} `));
        const srSpan = document.createElement('span');
        srSpan.className = 'visually-hidden';
        srSpan.textContent = hiddenLabelText;
        btn.appendChild(srSpan);
    };

    // بومی‌سازی دقیق زمان ثبت: همگام‌سازی رشته‌های UTC فاقد پسوند با منطقه زمانی مرورگر (رفع DEF-02)
    const formatDateTime = (isoDateStr) => {
        try {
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

// ۳. واکشی فهرست وظایف از سرور (GET /api/tasks) {#1abc9c, 21}
// ==========================================
    const fetchTasks = async () => {
        // نمایش وضعیت بارگذاری: اطلاع‌رسانی بصری به کاربر تا زمان دریافت پاسخ سرور
        loadingState.classList.remove('hidden');
        emptyState.classList.add('hidden');
        tasksContainer.innerHTML = '';

        try {
            const response = await fetch('/api/tasks');
            if (!response.ok) {
                throw new Error('خطا در دریافت لیست وظایف از سرور');
            }
            const tasks = await response.json();
            renderTasks(tasks);
        } catch (err) {
            showAlert(err.message || 'خطایی در برقراری ارتباط با سرور رخ داد.', 'error');
        } finally {
            loadingState.classList.add('hidden');
        }
    };
// ==========================================

// ۴. عملیات اسپرینت دوم: تغییر وضعیت، ویرایش و حذف وظیفه در سرور {#f1c40f, 73}
// ==========================================
    // ۴.۱. تغییر چرخشی وضعیت انجام وظیفه (PATCH) {#2ecc71, 21}
    // ارسال درخواست تغییر وضعیت انجام وظیفه (PATCH /api/tasks/{id}/toggle)
    const handleToggleStatus = async (task, btnEl) => {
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
            await fetchTasks();
        } catch (err) {
            showAlert(err.message || 'خطا در تغییر وضعیت وظیفه', 'error');
            await fetchTasks();
        }
    };

    // ۴.۲. ارسال تغییرات ویرایش عنوان و توضیحات (PUT) {#3498db, 28}
    // ارسال درخواست ویرایش عنوان و توضیحات وظیفه (PUT /api/tasks/{id})
    const handleUpdateTask = async (taskId, newTitle, newDesc, submitBtnEl) => {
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
                    description: newDesc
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

    // ۴.۳. حذف وظیفه از پایگاه‌داده با تایید سریع (DELETE) {#e74c3c, 19}
    // ارسال درخواست حذف وظیفه ثبت‌شده (DELETE /api/tasks/{id})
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

// ۵. ساخت فرم ویرایش درجا (Inline Edit) در داخل کارت وظیفه {#9b59b6, 164}
// ==========================================
    const openInlineEdit = (task, taskCard) => {
        taskCard.innerHTML = '';

        const editForm = document.createElement('form');
        editForm.className = 'inline-edit-form';
        editForm.noValidate = true;

        // ۵.۱. ساخت گروه ورودی عنوان جدید در فرم ویرایش درجا {#f1c40f, 57}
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

        // ۵.۲. ساخت گروه ورودی توضیحات و شمارنده کاراکتر در ویرایش {#1abc9c, 52}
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

        bindValidationHandlers(editTitleInput, titleErrorText, editTitleCounter, editDescInput, descErrorText, editDescCounter);

        // ۵.۳. دکمه‌های ذخیره/انصراف و اعتبارسنجی ارسال فرم ویرایش {#e67e22, 43}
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
        cancelBtn.addEventListener('click', () => fetchTasks());

        actionsDiv.appendChild(saveBtn);
        actionsDiv.appendChild(cancelBtn);

        editForm.appendChild(titleGroup);
        editForm.appendChild(descGroup);
        editForm.appendChild(actionsDiv);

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
            await handleUpdateTask(task.id, cleanedTitle, cleanedDesc, saveBtn);
        });

        taskCard.appendChild(editForm);
        editTitleInput.focus();
    };
// ==========================================

// ۶. ساخت و رندر ایمن کارت‌های وظایف و دکمه‌های عملیاتی در رابط کاربری {#e67e22, 137}
// ==========================================
    const renderTasks = (tasks) => {
        taskCountBadge.textContent = `${tasks.length} وظیفه`;

        // مدیریت حالت لیست خالی: نمایش پیام راهنما در صورت نبودن هیچ وظیفه‌ای
        if (!tasks || tasks.length === 0) {
            emptyState.classList.remove('hidden');
            tasksContainer.innerHTML = '';
            return;
        }

        emptyState.classList.add('hidden');
        tasksContainer.innerHTML = '';

        tasks.forEach(task => {
            // ۶.۱. رندر هدر کارت (شناسه، عنوان ایمن و نشان وضعیت) {#3498db, 37}
            const isDone = task.status === 'انجام‌شده';
            const taskCard = document.createElement('article');
            taskCard.className = `task-item${isDone ? ' completed' : ''}`;

            const header = document.createElement('div');
            header.className = 'task-item-header';

            const titleWrap = document.createElement('div');
            titleWrap.className = 'task-item-title-wrap';

            const idSpan = document.createElement('span');
            idSpan.className = 'task-id';
            idSpan.textContent = `#${task.id}`;

            // پیشگیری از حملات تزریق اسکریپت (XSS): استفاده از textContent به جای innerHTML
            const titleHeading = document.createElement('h3');
            titleHeading.className = 'task-item-title';
            titleHeading.textContent = task.title;

            titleWrap.appendChild(idSpan);
            titleWrap.appendChild(titleHeading);

            const statusBadge = document.createElement('span');
            statusBadge.className = `task-status-badge${isDone ? ' status-done' : ''}`;
            statusBadge.textContent = task.status;

            header.appendChild(titleWrap);
            header.appendChild(statusBadge);
            taskCard.appendChild(header);

            if (task.description && task.description.trim()) {
                const descP = document.createElement('p');
                descP.className = 'task-item-desc';
                descP.textContent = task.description;
                taskCard.appendChild(descP);
            }

            // ۶.۲. رندر ایمن تاریخ ثبت و دکمه‌های تغییر وضعیت/ویرایش {#9b59b6, 31}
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

            // ایجاد ایمن دکمه‌های عملیاتی با متن دسترس‌پذیر متمایز بدون تزریق HTML (رفع DEF-01)
            const actionsWrap = document.createElement('div');
            actionsWrap.className = 'task-actions';

            const toggleBtn = document.createElement('button');
            toggleBtn.type = 'button';
            toggleBtn.className = 'btn-action btn-toggle';
            toggleBtn.setAttribute('aria-pressed', isDone ? 'true' : 'false');
            setButtonContentSafe(toggleBtn, isDone ? '↩️ بازگردانی' : '✅ انجام شد', `وظیفه ${task.title}`);
            toggleBtn.addEventListener('click', () => handleToggleStatus(task, toggleBtn));

            const editBtn = document.createElement('button');
            editBtn.type = 'button';
            editBtn.className = 'btn-action btn-edit';
            setButtonContentSafe(editBtn, '✏️ ویرایش', `وظیفه ${task.title}`);
            editBtn.addEventListener('click', () => openInlineEdit(task, taskCard));

            // ۶.۳. رندر دکمه حذف و تایید سریع درجا (Inline Confirm) {#e74c3c, 50}
            const deleteWrap = document.createElement('span');
            const deleteBtn = document.createElement('button');
            deleteBtn.type = 'button';
            deleteBtn.className = 'btn-action btn-delete';
            setButtonContentSafe(deleteBtn, '🗑️ حذف', `وظیفه ${task.title}`);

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

// ۷. مدیریت رویداد ارسال فرم و ثبت وظیفه جدید (POST /api/tasks) {#e74c3c, 66}
// ==========================================
    taskForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const isTitleValid = validateControl(titleInput, 'title', true, mainTitleErrorText);
        const isDescValid = validateControl(descInput, 'desc', true, mainDescErrorText);

        // جلوگیری از ارسال عنوان نامعتبر، نقض محدودیت طول یا توضیحات صرفاً فاصله به سرور
        if (!isTitleValid) {
            titleInput.focus();
            showAlert(getTitleValidationError(titleInput.value), 'error');
            return;
        }
        if (!isDescValid) {
            descInput.focus();
            showAlert(getDescriptionValidationError(descInput.value), 'error');
            return;
        }

        const payload = {
            title: titleInput.value.trim(),
            description: descInput.value ? descInput.value.trim() : null
        };

        // جلوگیری از ارسال تکراری فرم (Double Submit): غیرفعال‌سازی دکمه در حین پردازش
        submitBtn.disabled = true;
        submitBtn.classList.add('loading');

        try {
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
            submitBtn.disabled = false;
            submitBtn.classList.remove('loading');
        }
    });

    // بارگذاری اولیه فهرست وظایف به محض آماده شدن صفحه
    fetchTasks();
});
// ==========================================
