/* ============================================================
   TimeSense — Client-side Utilities
   Sidebar toggle, mobile overlay, password visibility,
   flash message dismissal, and form feedback.
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  // ── Sidebar Toggle & Mobile Backdrop ────────────────────────────────────────
  const sidebarToggle = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('sidebar');
  const mainContent = document.querySelector('.main-content');
  const backdrop = document.getElementById('sidebarBackdrop');

  function openSidebar() {
    if (sidebar) sidebar.classList.add('open');
    if (backdrop) backdrop.classList.add('show');
    document.body.style.overflow = window.innerWidth <= 992 ? 'hidden' : '';
  }

  function closeSidebar() {
    if (sidebar) sidebar.classList.remove('open');
    if (backdrop) backdrop.classList.remove('show');
    document.body.style.overflow = '';
  }

  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', (e) => {
      e.stopPropagation();
      if (window.innerWidth <= 992) {
        if (sidebar.classList.contains('open')) {
          closeSidebar();
        } else {
          openSidebar();
        }
      } else {
        // Desktop collapse
        sidebar.classList.toggle('collapsed');
        if (mainContent) mainContent.classList.toggle('expanded');
      }
    });
  }

  if (backdrop) {
    backdrop.addEventListener('click', closeSidebar);
  }

  // Close sidebar on ESC key
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && sidebar && sidebar.classList.contains('open')) {
      closeSidebar();
    }
  });

  // Handle window resize
  window.addEventListener('resize', () => {
    if (window.innerWidth > 992) {
      if (backdrop) backdrop.classList.remove('show');
      document.body.style.overflow = '';
    }
  });

  // ── Auto-dismiss Flash Messages ─────────────────────────────────────────────
  document.querySelectorAll('.alert').forEach(alert => {
    setTimeout(() => {
      try {
        if (window.bootstrap && bootstrap.Alert) {
          const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
          if (bsAlert) bsAlert.close();
        } else {
          alert.style.transition = 'opacity 0.4s ease';
          alert.style.opacity = '0';
          setTimeout(() => alert.remove(), 400);
        }
      } catch (err) {
        alert.remove();
      }
    }, 5000);
  });

  // ── Form loading state (without blocking form submit) ────────────────────────
  document.querySelectorAll('form').forEach(form => {
    form.addEventListener('submit', function (e) {
      // Don't disable if form is invalid
      if (this.checkValidity && !this.checkValidity()) {
        return;
      }
      const btn = this.querySelector('button[type="submit"]');
      if (btn && !btn.dataset.noSpinner) {
        // Delay slightly to let form submission proceed
        setTimeout(() => {
          btn.disabled = true;
          const originalText = btn.innerHTML;
          btn.dataset.originalText = originalText;
          btn.innerHTML = `<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>Processing…`;
        }, 10);
      }
    });
  });

  // ── Bootstrap Tooltips ──────────────────────────────────────────────────────
  if (window.bootstrap && bootstrap.Tooltip) {
    const tooltipEls = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltipEls.forEach(el => new bootstrap.Tooltip(el));
  }
});

// ── Password Visibility Toggle (Global Function) ──────────────────────────────
function togglePassword(fieldId) {
  const field = document.getElementById(fieldId);
  const icon = document.getElementById('eye-' + fieldId);
  if (!field || !icon) return;

  if (field.type === 'password') {
    field.type = 'text';
    icon.className = 'bi bi-eye-slash';
  } else {
    field.type = 'password';
    icon.className = 'bi bi-eye';
  }
}
