// ۰. مقداردهی اولیه عناصر DOM و انتخابگرهای صفحه {#2ecc71, 13}
// ==========================================
document.addEventListener('DOMContentLoaded', () => {
    // کش کردن مراجع عناصر صفحه: جلوگیری از پیمایش تکراری درخت DOM در رویدادها
    const taskForm = document.getElementById('task-form');
    const titleInput = document.getElementById('task-title');
    const descInput = document.getElementById('task-desc');
    const submitBtn = document.getElementById('submit-btn');
    const tasksContainer = document.getElementById('tasks-container');
    const taskCountBadge = document.getElementById('task-count-badge');
    const emptyState = document.getElementById('empty-state');
    const loadingState = document.getElementById('loading-state');
    const alertBanner = document.getElementById('alert-banner');
// ==========================================

// ۱. همگام‌سازی وضعیت دسترس‌پذیری (ARIA) با اعتبارسنجی فیلدها {#9b59b6, 33}
// ==========================================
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

    // انطباق با استانداردهای صفحه‌خوان‌ها: به‌روزرسانی پویا ویژگی aria-invalid و کلاس پشتیبان
    const setFieldValidity = (el, forceInvalid = false) => {
        if (!el) return;
        const isInvalid = forceInvalid || !el.checkValidity() || !el.value.trim();
        el.classList.toggle('user-invalid-fallback', isInvalid);
        el.setAttribute('aria-invalid', isInvalid ? 'true' : 'false');
        linkError(el, isInvalid);
    };

    titleInput.addEventListener('blur', () => {
        if (titleInput.matches(':user-invalid') || (titleInput.value !== '' && !titleInput.value.trim())) {
            setFieldValidity(titleInput, true);
        }
    });
    titleInput.addEventListener('input', () => {
        if (titleInput.getAttribute('aria-invalid') === 'true' && titleInput.value.trim().length > 0) {
            setFieldValidity(titleInput, false);
        }
    });
// ==========================================

// ۲. توابع کمکی نمایش اعلان‌ها و فرمت‌بندی تاریخ شمسی {#3498db, 31}
// ==========================================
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

    // بومی‌سازی نمایش زمان برای کاربر فارسی‌زبان: تبدیل تاریخ میلادی به تقویم شمسی
    const formatDateTime = (isoDateStr) => {
        try {
            const date = new Date(isoDateStr);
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

// ۴. عملیات اسپرینت دوم: تغییر وضعیت، ویرایش و حذف وظیفه در سرور {#f1c40f, 71}
// ==========================================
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
                throw new Error(errData.detail || 'خطا در تغییر وضعیت وظیفه.');
            }
            const updated = await response.json();
            showAlert(`وضعیت وظیفه «${updated.title}» به «${updated.status}» تغییر یافت.`, 'success');
            await fetchTasks();
        } catch (err) {
            showAlert(err.message || 'خطا در تغییر وضعیت وظیفه', 'error');
            await fetchTasks();
        }
    };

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
                const errMsg = errData.detail || 'ویرایش وظیفه با خطا مواجه شد.';
                throw new Error(typeof errMsg === 'string' ? errMsg : JSON.stringify(errMsg));
            }
            const updated = await response.json();
            showAlert(`وظیفه #${updated.id} («${updated.title}») با موفقیت ویرایش شد.`, 'success');
            await fetchTasks();
        } catch (err) {
            showAlert(err.message || 'خطا در ویرایش وظیفه', 'error');
            submitBtnEl.disabled = false;
        }
    };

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
                throw new Error(errData.detail || 'حذف وظیفه با خطا مواجه شد.');
            }
            showAlert(`وظیفه «${task.title}» با موفقیت از پایگاه داده حذف شد.`, 'success');
            await fetchTasks();
        } catch (err) {
            showAlert(err.message || 'خطا در حذف وظیفه', 'error');
            await fetchTasks();
        }
    };
// ==========================================

// ۵. ساخت فرم ویرایش درجا (Inline Edit) در داخل کارت وظیفه {#9b59b6, 106}
// ==========================================
    const openInlineEdit = (task, taskCard) => {
        taskCard.innerHTML = '';

        const editForm = document.createElement('form');
        editForm.className = 'inline-edit-form';
        editForm.noValidate = true;

        const titleGroup = document.createElement('div');
        titleGroup.className = 'form-group';

        const titleLabel = document.createElement('label');
        titleLabel.className = 'form-label';
        titleLabel.htmlFor = `edit-title-${task.id}`;
        titleLabel.innerHTML = `ویرایش عنوان وظیفه #${task.id} <span class="required-star" aria-hidden="true">*</span>`;

        const titleHint = document.createElement('div');
        titleHint.id = `edit-hint-${task.id}`;
        titleHint.className = 'hint-text';
        titleHint.textContent = 'عنوان جدید نمی‌تواند خالی یا صرفاً فاصله باشد.';

        const editTitleInput = document.createElement('input');
        editTitleInput.type = 'text';
        editTitleInput.id = `edit-title-${task.id}`;
        editTitleInput.className = 'form-input';
        editTitleInput.required = true;
        editTitleInput.minLength = 1;
        editTitleInput.maxLength = 150;
        editTitleInput.value = task.title;
        editTitleInput.setAttribute('aria-invalid', 'false');
        editTitleInput.setAttribute('aria-describedby', `edit-hint-${task.id}`);
        editTitleInput.dataset.error = `edit-error-${task.id}`;

        const titleError = document.createElement('div');
        titleError.id = `edit-error-${task.id}`;
        titleError.className = 'error-msg';
        titleError.innerHTML = `<span class="error-icon" role="img" aria-label="خطا">⚠️</span><span>عنوان جدید وظیفه نمی‌تواند خالی یا صرفاً فاصله باشد.</span>`;

        editTitleInput.addEventListener('blur', () => {
            if (!editTitleInput.value.trim()) setFieldValidity(editTitleInput, true);
        });
        editTitleInput.addEventListener('input', () => {
            if (editTitleInput.value.trim().length > 0) setFieldValidity(editTitleInput, false);
        });

        titleGroup.appendChild(titleLabel);
        titleGroup.appendChild(titleHint);
        titleGroup.appendChild(editTitleInput);
        titleGroup.appendChild(titleError);

        const descGroup = document.createElement('div');
        descGroup.className = 'form-group';

        const descLabel = document.createElement('label');
        descLabel.className = 'form-label';
        descLabel.htmlFor = `edit-desc-${task.id}`;
        descLabel.textContent = 'ویرایش توضیحات (اختیاری)';

        const editDescInput = document.createElement('textarea');
        editDescInput.id = `edit-desc-${task.id}`;
        editDescInput.className = 'form-textarea';
        editDescInput.rows = 2;
        editDescInput.maxLength = 1000;
        editDescInput.value = task.description || '';

        descGroup.appendChild(descLabel);
        descGroup.appendChild(editDescInput);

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
            const cleanedTitle = editTitleInput.value ? editTitleInput.value.trim() : '';
            if (!cleanedTitle) {
                setFieldValidity(editTitleInput, true);
                editTitleInput.focus();
                showAlert('عنوان جدید وظیفه نمی‌تواند خالی یا صرفاً فاصله باشد.', 'error');
                return;
            }
            const cleanedDesc = editDescInput.value ? editDescInput.value.trim() : null;
            await handleUpdateTask(task.id, cleanedTitle, cleanedDesc, saveBtn);
        });

        taskCard.appendChild(editForm);
        editTitleInput.focus();
    };
// ==========================================

// ۶. ساخت و رندر ایمن کارت‌های وظایف و دکمه‌های عملیاتی در رابط کاربری {#e67e22, 127}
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

            const footer = document.createElement('div');
            footer.className = 'task-item-footer';

            const dateSpan = document.createElement('span');
            dateSpan.className = 'task-date';
            dateSpan.innerHTML = `<span aria-hidden="true">🕒</span> <span>زمان ثبت: ${formatDateTime(task.created_at)}</span>`;

            // ایجاد دکمه‌های عملیاتی اسپرینت دوم با نام‌های دسترس‌پذیر متمایز برای صفحه‌خوان‌ها
            const actionsWrap = document.createElement('div');
            actionsWrap.className = 'task-actions';

            const toggleBtn = document.createElement('button');
            toggleBtn.type = 'button';
            toggleBtn.className = 'btn-action btn-toggle';
            toggleBtn.setAttribute('aria-pressed', isDone ? 'true' : 'false');
            toggleBtn.innerHTML = `${isDone ? '↩️ بازگردانی' : '✅ انجام شد'} <span class="visually-hidden">وظیفه ${task.title}</span>`;
            toggleBtn.addEventListener('click', () => handleToggleStatus(task, toggleBtn));

            const editBtn = document.createElement('button');
            editBtn.type = 'button';
            editBtn.className = 'btn-action btn-edit';
            editBtn.innerHTML = `✏️ ویرایش <span class="visually-hidden">وظیفه ${task.title}</span>`;
            editBtn.addEventListener('click', () => openInlineEdit(task, taskCard));

            const deleteWrap = document.createElement('span');
            const deleteBtn = document.createElement('button');
            deleteBtn.type = 'button';
            deleteBtn.className = 'btn-action btn-delete';
            deleteBtn.innerHTML = `🗑️ حذف <span class="visually-hidden">وظیفه ${task.title}</span>`;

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
                yesBtn.innerHTML = `تایید حذف <span class="visually-hidden">وظیفه ${task.title}</span>`;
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

// ۷. مدیریت رویداد ارسال فرم و ثبت وظیفه جدید (POST /api/tasks) {#e74c3c, 60}
// ==========================================
    taskForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const rawTitle = titleInput.value;
        const trimmedTitle = rawTitle ? rawTitle.trim() : '';

        // جلوگیری از ارسال درخواست نامعتبر به سرور: بررسی خالی نبودن عنوان پس از حذف فواصل
        if (!trimmedTitle) {
            setFieldValidity(titleInput, true);
            titleInput.focus();
            showAlert('لطفاً عنوان وظیفه را وارد نمایید. عنوان نمی‌تواند خالی یا شامل صرفاً کاراکترهای فاصله باشد.', 'error');
            return;
        }

        const payload = {
            title: trimmedTitle,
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
                const errData = await response.json();
                const errMsg = errData.detail || 'ثبت وظیفه با خطا مواجه شد.';
                throw new Error(typeof errMsg === 'string' ? errMsg : JSON.stringify(errMsg));
            }

            const createdTask = await response.json();
            showAlert(`وظیفه «${createdTask.title}» با موفقیت ذخیره شد.`, 'success');

            taskForm.reset();
            setFieldValidity(titleInput, false);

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
