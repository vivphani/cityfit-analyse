// Shared navbar + auth utilities

const API = 'http://localhost:8000';

function getUser() {
  try { return JSON.parse(sessionStorage.getItem('cityfit_user') || 'null'); } catch { return null; }
}

function setUser(u) { sessionStorage.setItem('cityfit_user', JSON.stringify(u)); }

function logout() {
  sessionStorage.removeItem('cityfit_user');
  sessionStorage.removeItem('cityfit_prefs');
  sessionStorage.removeItem('cityfit_selected_city');
  window.location.href = 'index.html';
}

function requireAuth() {
  if (!getUser()) { window.location.href = 'login.html'; return false; }
  return true;
}

function renderNav(activePage) {
  const user = getUser();
  const pages = [
    { id: 'home',    label: 'Home',        href: 'index.html' },
    { id: 'find',    label: 'Find City',   href: 'preferences.html' },
    { id: 'profile', label: 'My Profile',  href: 'profile.html' },
  ];

  const links = pages.map(p =>
    `<a href="${p.href}" class="${activePage === p.id ? 'active' : ''}">${p.label}</a>`
  ).join('');

  const authSection = user
    ? `<div id="nav-user-info">
         <div class="nav-avatar">${user.full_name ? user.full_name[0].toUpperCase() : user.username[0].toUpperCase()}</div>
         <span>${user.full_name || user.username}</span>
         <button class="nav-btn outline" onclick="logout()">Logout</button>
       </div>`
    : `<div class="nav-actions">
         <a href="login.html"><button class="nav-btn outline">Login</button></a>
         <a href="signup.html"><button class="nav-btn primary">Sign Up</button></a>
       </div>`;

  document.body.insertAdjacentHTML('afterbegin', `
    <nav class="navbar">
      <a href="index.html" class="nav-brand">🏙️ <span>CityFit</span> Analyse</a>
      <div class="nav-links">${links}</div>
      ${authSection}
    </nav>
    <div class="toast" id="toast"></div>
  `);
}

function showToast(msg, type = '') {
  const t = document.getElementById('toast');
  if (!t) return;
  t.textContent = msg;
  t.className = `toast ${type} show`;
  setTimeout(() => { t.className = 'toast'; }, 3200);
}

function showLoading(show) {
  const el = document.getElementById('loading-overlay');
  if (el) el.classList.toggle('show', show);
}

async function apiFetch(path, opts = {}) {
  const res = await fetch(API + path, {
    headers: { 'Content-Type': 'application/json', ...(opts.headers || {}) },
    ...opts,
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Request failed');
  return data;
}

function formatINR(n) {
  if (!n) return '—';
  if (n >= 100000) return '₹' + (n / 100000).toFixed(1) + 'L';
  if (n >= 1000) return '₹' + (n / 1000).toFixed(0) + 'K';
  return '₹' + n;
}

function scoreClass(v) {
  return v >= 65 ? 'high' : v >= 40 ? 'mid' : 'low';
}

function starRating(r) {
  const full = Math.floor(r);
  const half = r % 1 >= 0.5 ? 1 : 0;
  return '★'.repeat(full) + (half ? '½' : '') + '☆'.repeat(5 - full - half);
}

function updateSlider(input) {
  const pct = ((input.value - input.min) / (input.max - input.min)) * 100;
  input.style.background = `linear-gradient(to right, var(--saffron) 0%, var(--saffron) ${pct}%, #ddd ${pct}%)`;
  const valEl = document.getElementById('val_' + input.id);
  if (valEl) valEl.textContent = input.value;
}

function initSliders() {
  document.querySelectorAll('input[type="range"]').forEach(s => {
    updateSlider(s);
    s.addEventListener('input', () => updateSlider(s));
  });
}

function chipSelect(groupId, value, multi = false) {
  const group = document.getElementById(groupId);
  if (!group) return;
  group.querySelectorAll('.chip').forEach(c => {
    if (multi) {
      if (c.dataset.value === value) c.classList.toggle('selected');
    } else {
      c.classList.toggle('selected', c.dataset.value === value);
    }
  });
}

function getChipValue(groupId) {
  const group = document.getElementById(groupId);
  if (!group) return null;
  const sel = group.querySelector('.chip.selected');
  return sel ? sel.dataset.value : null;
}

function initChips() {
  document.querySelectorAll('.chip[data-group]').forEach(chip => {
    chip.addEventListener('click', () => {
      const group = chip.dataset.group;
      const multi = chip.dataset.multi === 'true';
      chipSelect(group, chip.dataset.value, multi);
    });
  });
}
