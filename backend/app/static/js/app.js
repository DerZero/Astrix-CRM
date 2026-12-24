// ═══════════════════════════════════════════════════════════════
// Astrix CRM — dashboard логика
// backend/app/static/js/app.js
// ═══════════════════════════════════════════════════════════════

const API_BASE = '/api/v1';
let accessToken = localStorage.getItem('accessToken');
let currentSettings = null;

// ─────────────────────────────────────────────────────────────
// Инициализация
// ─────────────────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
    if (accessToken) {
        checkAuth();
    } else {
        showLogin();
    }
});

// ─────────────────────────────────────────────────────────────
// Авторизация
// ─────────────────────────────────────────────────────────────

async function login(event) {
    event.preventDefault();
    
    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;
    
    try {
        const formData = new URLSearchParams();
        formData.append('username', email);
        formData.append('password', password);
        
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: formData,
        });
        
        if (!response.ok) {
            throw new Error('Неверный email или пароль');
        }
        
        const data = await response.json();
        accessToken = data.access_token;
        localStorage.setItem('accessToken', accessToken);
        
        await checkAuth();
    } catch (error) {
        document.getElementById('loginError').textContent = error.message;
    }
}

async function checkAuth() {
    try {
        const response = await fetch(`${API_BASE}/users/me`, {
            headers: {
                'Authorization': `Bearer ${accessToken}`,
            },
        });
        
        if (!response.ok) {
            throw new Error('Не авторизован');
        }
        
        const user = await response.json();
        document.getElementById('userEmail').textContent = user.email;
        
        if (!user.is_superuser) {
            alert('Доступ запрещён. Требуются права администратора.');
            logout();
            return;
        }
        
        showDashboard();
        await loadSettings();
    } catch (error) {
        logout();
    }
}

function logout() {
    accessToken = null;
    localStorage.removeItem('accessToken');
    showLogin();
}

function showLogin() {
    document.getElementById('loginForm').style.display = 'block';
    document.getElementById('dashboard').style.display = 'none';
}

function showDashboard() {
    document.getElementById('loginForm').style.display = 'none';
    document.getElementById('dashboard').style.display = 'block';
}

// ─────────────────────────────────────────────────────────────
// Загрузка настроек
// ─────────────────────────────────────────────────────────────

async function loadSettings() {
    try {
        const response = await fetch(`${API_BASE}/settings/`, {
            headers: {
                'Authorization': `Bearer ${accessToken}`,
            },
        });
        
        if (!response.ok) {
            throw new Error('Не удалось загрузить настройки');
        }
        
        const data = await response.json();
        currentSettings = data.settings;
        
        // Заполняем форму
        populateForm(currentSettings);
    } catch (error) {
        alert(error.message);
    }
}

function populateForm(settings) {
    // Общие
    document.getElementById('company_name').value = settings.company_name || '';
    document.getElementById('company_email').value = settings.company_email || '';
    document.getElementById('timezone').value = settings.timezone || 'UTC';
    document.getElementById('locale').value = settings.locale || 'ru';
    document.getElementById('default_currency').value = settings.default_currency || 'USD';
    document.getElementById('date_format').value = settings.date_format || 'YYYY-MM-DD';
    document.getElementById('time_format').value = settings.time_format || '24h';
    
    // CRM
    document.getElementById('default_funnel_name').value = settings.default_funnel_name || '';
    document.getElementById('default_lead_source').value = settings.default_lead_source || '';
    document.getElementById('max_leads_per_user').value = settings.max_leads_per_user || 1000;
    document.getElementById('max_deals_per_user').value = settings.max_deals_per_user || 500;
    
    // Уведомления
    document.getElementById('email_notifications_enabled').checked = settings.email_notifications_enabled || false;
    document.getElementById('smtp_host').value = settings.smtp_host || '';
    document.getElementById('smtp_port').value = settings.smtp_port || 587;
    document.getElementById('smtp_user').value = settings.smtp_user || '';
    document.getElementById('smtp_password').value = settings.smtp_password || '';
    document.getElementById('smtp_use_tls').checked = settings.smtp_use_tls !== false;
    
    // API-ключи
    const apiKeys = settings.api_keys || {};
    document.getElementById('telegram_bot_token').value = apiKeys.telegram_bot_token || '';
    document.getElementById('openai_api_key').value = apiKeys.openai_api_key || '';
    document.getElementById('stripe_secret_key').value = apiKeys.stripe_secret_key || '';
    document.getElementById('google_maps_api_key').value = apiKeys.google_maps_api_key || '';
    document.getElementById('custom_webhook_url').value = apiKeys.custom_webhook_url || '';
    
    // Безопасность
    document.getElementById('session_timeout_minutes').value = settings.session_timeout_minutes || 30;
    document.getElementById('require_2fa').checked = settings.require_2fa || false;
    document.getElementById('theme').value = settings.theme || 'light';
    document.getElementById('items_per_page').value = settings.items_per_page || 25;
    document.getElementById('rust_validation_enabled').checked = settings.rust_validation_enabled !== false;
    document.getElementById('redis_cache_enabled').checked = settings.redis_cache_enabled !== false;
}

// ─────────────────────────────────────────────────────────────
// Сохранение настроек
// ─────────────────────────────────────────────────────────────

async function saveSettings() {
    const statusEl = document.getElementById('saveStatus');
    statusEl.textContent = 'Сохранение...';
    statusEl.className = 'status';
    
    try {
        const settings = collectFormData();
        
        const response = await fetch(`${API_BASE}/settings/`, {
            method: 'PUT',
            headers: {
                'Authorization': `Bearer ${accessToken}`,
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ settings }),
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Ошибка сохранения');
        }
        
        statusEl.textContent = '✅ Сохранено успешно!';
        statusEl.className = 'status success';
        
        setTimeout(() => {
            statusEl.textContent = '';
        }, 3000);
    } catch (error) {
        statusEl.textContent = `❌ ${error.message}`;
        statusEl.className = 'status error';
    }
}

function collectFormData() {
    return {
        // Общие
        company_name: document.getElementById('company_name').value,
        company_email: document.getElementById('company_email').value,
        timezone: document.getElementById('timezone').value,
        locale: document.getElementById('locale').value,
        default_currency: document.getElementById('default_currency').value,
        date_format: document.getElementById('date_format').value,
        time_format: document.getElementById('time_format').value,
        
        // CRM
        default_funnel_name: document.getElementById('default_funnel_name').value,
        default_lead_source: document.getElementById('default_lead_source').value,
        max_leads_per_user: parseInt(document.getElementById('max_leads_per_user').value),
        max_deals_per_user: parseInt(document.getElementById('max_deals_per_user').value),
        
        // Уведомления
        email_notifications_enabled: document.getElementById('email_notifications_enabled').checked,
        smtp_host: document.getElementById('smtp_host').value,
        smtp_port: parseInt(document.getElementById('smtp_port').value),
        smtp_user: document.getElementById('smtp_user').value,
        smtp_password: document.getElementById('smtp_password').value,
        smtp_use_tls: document.getElementById('smtp_use_tls').checked,
        
        // API-ключи
        api_keys: {
            telegram_bot_token: document.getElementById('telegram_bot_token').value,
            openai_api_key: document.getElementById('openai_api_key').value,
            stripe_secret_key: document.getElementById('stripe_secret_key').value,
            google_maps_api_key: document.getElementById('google_maps_api_key').value,
            custom_webhook_url: document.getElementById('custom_webhook_url').value,
        },
        
        // Безопасность
        session_timeout_minutes: parseInt(document.getElementById('session_timeout_minutes').value),
        require_2fa: document.getElementById('require_2fa').checked,
        theme: document.getElementById('theme').value,
        items_per_page: parseInt(document.getElementById('items_per_page').value),
        rust_validation_enabled: document.getElementById('rust_validation_enabled').checked,
        redis_cache_enabled: document.getElementById('redis_cache_enabled').checked,
    };
}

// ─────────────────────────────────────────────────────────────
// Factory Reset
// ─────────────────────────────────────────────────────────────

async function factoryReset(event) {
    event.preventDefault();
    
    const confirm = document.getElementById('resetConfirm').checked;
    const confirmText = document.getElementById('resetConfirmText').value;
    
    if (!confirm || confirmText !== 'RESET') {
        alert('Пожалуйста, подтвердите сброс настроек');
        return;
    }
    
    if (!confirm('Вы уверены? Это действие необратимо!')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/settings/reset`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${accessToken}`,
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                confirm: true,
                confirm_text: 'RESET',
            }),
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Ошибка сброса');
        }
        
        alert('✅ Настройки успешно сброшены до заводских!');
        await loadSettings();
        
        // Очищаем форму подтверждения
        document.getElementById('resetConfirm').checked = false;
        document.getElementById('resetConfirmText').value = '';
    } catch (error) {
        alert(`❌ ${error.message}`);
    }
}

// ─────────────────────────────────────────────────────────────
// Переключение вкладок
// ─────────────────────────────────────────────────────────────

function showTab(tabName) {
    // Убираем active у всех вкладок
    document.querySelectorAll('.tab').forEach(tab => tab.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
    
    // Добавляем active к выбранной
    event.target.classList.add('active');
    document.getElementById(`tab-${tabName}`).classList.add('active');
}