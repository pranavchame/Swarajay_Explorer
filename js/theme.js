'use strict';
(() => {
  const key = 'swarajya-reading-theme';
  const root = document.documentElement;
  function storedTheme() {
    try { return localStorage.getItem(key) === 'dark' ? 'dark' : 'light'; }
    catch { return 'light'; }
  }
  function apply(theme) {
    root.dataset.theme = theme;
    const toggle = document.querySelector('[data-theme-toggle]');
    if (toggle) toggle.setAttribute('aria-pressed', String(theme === 'dark'));
    const browserColor = document.querySelector('meta[name="theme-color"]');
    if (browserColor) browserColor.content = theme === 'dark' ? '#14221e' : '#f8f5ee';
  }
  apply(storedTheme());
  document.addEventListener('DOMContentLoaded', () => {
    apply(root.dataset.theme);
    document.querySelector('[data-theme-toggle]')?.addEventListener('click', () => {
      const theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem(key, theme); } catch { /* Keep the choice for this page. */ }
      apply(theme);
    });
  });
  addEventListener('storage', event => {
    if (event.key === key || event.key === null) apply(storedTheme());
  });
})();
