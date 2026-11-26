/* main.js — TimeSense client-side utilities */

// ── Sidebar Toggle ────────────────────────────────────────────────────────────
const sidebarToggle = document.getElementById('sidebarToggle');
const sidebar       = document.getElementById('sidebar');
const mainContent   = document.querySelector('.main-content');

if (sidebarToggle && sidebar) {
  sidebarToggle.addEventListener('click', () => {
    sidebar.classList.toggle('collapsed');
    if (mainContent) mainContent.classList.toggle('expanded');
    // On mobile, use open class instead
    if (window.innerWidth <= 992) {
      sidebar.classList.remove('collapsed');
      sidebar.classList.toggle('open');
    }
  });
}

// ── Password Toggle ───────────────────────────────────────────────────────────
function togglePassword(fieldId) {
  const field = document.getElementById(fieldId);
  const icon  = document.getElementById('eye-' + fieldId);
  if (!field || !icon) return;

  if (field.type === 'password') {
    field.type = 'text';
    icon.className = 'bi bi-eye-slash';
  } else {
    field.type = 'password';
    icon.className = 'bi bi-eye';
  }
}

// ── Auto-dismiss Flash Messages ───────────────────────────────────────────────
document.querySelectorAll('.alert').forEach(alert => {
  setTimeout(() => {
    const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
    if (bsAlert) bsAlert.close();
  }, 5000);
});

// ── Active nav highlight (fallback) ──────────────────────────────────────────
document.querySelectorAll('.nav-item').forEach(item => {
  if (item.href && window.location.pathname === new URL(item.href, window.location.origin).pathname) {
    item.classList.add('active');
  }
});

// ── Form loading state ────────────────────────────────────────────────────────
document.querySelectorAll('form').forEach(form => {
  form.addEventListener('submit', function() {
    const btn = this.querySelector('button[type="submit"]');
    if (btn) {
      btn.disabled = true;
      btn.innerHTML = `<span class="spinner-border spinner-border-sm me-2"></span>Processing…`;
    }
  });
});

// ── Tooltip init (Bootstrap) ──────────────────────────────────────────────────
const tooltipEls = document.querySelectorAll('[data-bs-toggle="tooltip"]');
tooltipEls.forEach(el => new bootstrap.Tooltip(el));
