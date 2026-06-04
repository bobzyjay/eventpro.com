const sidebar = document.getElementById('sidebar');
const toggle = document.getElementById('sidebarToggle');
const overlay = document.getElementById('sidebarOverlay');

function openSidebar(){ sidebar?.classList.remove('-translate-x-full'); overlay?.classList.remove('hidden'); }
function closeSidebar(){ sidebar?.classList.add('-translate-x-full'); overlay?.classList.add('hidden'); }
toggle?.addEventListener('click', openSidebar);
overlay?.addEventListener('click', closeSidebar);

document.querySelectorAll('[data-confirm]').forEach((btn) => {
  btn.addEventListener('click', (e) => {
    if (!confirm(btn.dataset.confirm || 'Are you sure?')) e.preventDefault();
  });
});

function copyToClipboard(id, successText = 'Copied!') {
  const input = document.getElementById(id);
  if (!input) return;
  input.select();
  navigator.clipboard?.writeText(input.value).then(() => showToast(successText)).catch(() => document.execCommand('copy'));
}

function showToast(message) {
  const toast = document.createElement('div');
  toast.className = 'fixed bottom-5 right-5 z-50 rounded-2xl border border-white/10 bg-card px-5 py-3 text-sm font-bold text-text shadow-soft';
  toast.textContent = message;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 2400);
}

function applyIconFallbacks() {
  const labels = {
    activity: 'A',
    bell: 'B',
    calendar: 'D',
    'calendar-check': 'C',
    'calendar-days': 'D',
    'calendar-plus': '+',
    'clock-3': 'T',
    copy: 'C',
    'edit-3': 'E',
    'external-link': 'O',
    layout-dashboard: 'D',
    link: 'L',
    mail: 'M',
    'map-pin': 'P',
    menu: '=',
    plus: '+',
    'plus-circle': '+',
    'refresh-cw': 'R',
    rocket: 'R',
    save: 'S',
    search: 'S',
    send: 'S',
    settings: 'G',
    sparkles: '*',
    trash: 'X',
    users: 'U'
  };

  document.querySelectorAll('[data-lucide]').forEach((icon) => {
    const name = icon.getAttribute('data-lucide');
    icon.classList.add('icon-fallback');
    icon.textContent = labels[name] || '?';
    icon.setAttribute('aria-hidden', 'true');
  });
}

window.applyIconFallbacks = applyIconFallbacks;
