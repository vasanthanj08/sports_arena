/* ─────────────────────────────────────────────────────────────
   api.js  — Shared API helper for Sports Arena frontend
   Include via <script src="api.js"></script> on every page.
   ───────────────────────────────────────────────────────────── */

const API_BASE = window.location.origin + '/api';

/* ── Token helpers ───────────────────────────────────────── */
function getToken() { return localStorage.getItem('sa_token'); }
function setToken(t) { localStorage.setItem('sa_token', t); }
function clearToken() { localStorage.removeItem('sa_token'); }

/* ── User helpers ────────────────────────────────────────── */
function getUser() { try { return JSON.parse(localStorage.getItem('sa_user')); } catch { return null; } }
function setUser(u) { localStorage.setItem('sa_user', JSON.stringify(u)); }
function clearUser() { localStorage.removeItem('sa_user'); }

/* ── Auth guard ──────────────────────────────────────────── */
function requireAuth() {
    if (!getToken()) {
        window.location.href = '/loginpage.html';
        return false;
    }
    return true;
}

/* ── Logout ──────────────────────────────────────────────── */
function logout() {
    clearToken();
    clearUser();
    window.location.href = '/loginpage.html';
}

/* ── Redirect by role after login / register ─────────────── */
function redirectByRole(user) {
    switch (user.role) {
        case 'owner': window.location.href = '/turfowner.html'; break;
        case 'admin': window.location.href = '/admindashboard.html'; break;
        default: window.location.href = '/userdashboard.html'; break;
    }
}

/* ── Fetch wrapper ───────────────────────────────────────── */
async function apiFetch(endpoint, options = {}) {
    const url = endpoint.startsWith('http') ? endpoint : API_BASE + endpoint;
    const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
    const token = getToken();
    if (token) headers['Authorization'] = 'Bearer ' + token;

    const res = await fetch(url, { ...options, headers });
    const data = await res.json().catch(() => ({}));

    if (!res.ok) {
        const msg = data.error || data.message || `Request failed (${res.status})`;
        throw { status: res.status, message: msg, data };
    }
    return data;
}

/* ── Toast notifications ─────────────────────────────────── */
function showToast(message, type = 'success') {
    // Remove existing toast
    const existing = document.getElementById('sa-toast');
    if (existing) existing.remove();

    const colors = {
        success: { bg: 'rgba(0,230,118,0.15)', border: 'rgba(0,230,118,0.4)', text: '#00E676' },
        error: { bg: 'rgba(239,68,68,0.15)', border: 'rgba(239,68,68,0.4)', text: '#EF4444' },
        info: { bg: 'rgba(59,130,246,0.15)', border: 'rgba(59,130,246,0.4)', text: '#3B82F6' },
    };
    const c = colors[type] || colors.info;

    const toast = document.createElement('div');
    toast.id = 'sa-toast';
    toast.textContent = message;
    Object.assign(toast.style, {
        position: 'fixed', top: '24px', right: '24px', zIndex: '99999',
        padding: '14px 28px', borderRadius: '12px',
        background: c.bg, border: '1px solid ' + c.border, color: c.text,
        fontFamily: "'DM Sans', sans-serif", fontSize: '0.9rem', fontWeight: '600',
        backdropFilter: 'blur(12px)', boxShadow: '0 8px 32px rgba(0,0,0,0.3)',
        animation: 'toastIn 0.3s ease forwards',
    });

    // Inject animation if not present
    if (!document.getElementById('sa-toast-style')) {
        const style = document.createElement('style');
        style.id = 'sa-toast-style';
        style.textContent = `
      @keyframes toastIn  { from { opacity:0; transform:translateY(-20px); } to { opacity:1; transform:translateY(0); } }
      @keyframes toastOut { from { opacity:1; transform:translateY(0); } to { opacity:0; transform:translateY(-20px); } }
    `;
        document.head.appendChild(style);
    }

    document.body.appendChild(toast);
    setTimeout(() => {
        toast.style.animation = 'toastOut 0.3s ease forwards';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

/* ── Populate user UI elements (name in nav, initials, etc.) */
function populateUserUI() {
    const user = getUser();
    if (!user) return;

    // Profile initials (e.g. "JD")
    const initials = user.name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2);

    // Update all elements with data-user-* attributes
    document.querySelectorAll('[data-user-name]').forEach(el => el.textContent = user.name);
    document.querySelectorAll('[data-user-email]').forEach(el => el.textContent = user.email);
    document.querySelectorAll('[data-user-initials]').forEach(el => el.textContent = initials);
    document.querySelectorAll('[data-user-firstname]').forEach(el => {
        el.textContent = user.name.split(' ')[0];
    });
}

/* ── Auto-run on page load ───────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
    populateUserUI();

    // Wire up all sign-out links / buttons
    document.querySelectorAll('[data-action="logout"]').forEach(el => {
        el.addEventListener('click', (e) => { e.preventDefault(); logout(); });
    });
});
