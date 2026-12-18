/* KitLedger — shared behaviour (theme, navigation, tabs, copy, small formatting helpers).
   Pure vanilla JS. No network requests, no dependencies. */
(function () {
  'use strict';

  var root = document.documentElement;

  /* ---------- Theme ---------- */
  var toggle = document.getElementById('theme-toggle');
  function syncThemeLabel() {
    if (!toggle) return;
    var dark = root.getAttribute('data-theme') === 'dark';
    toggle.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
    toggle.setAttribute('title', dark ? 'Switch to light mode' : 'Switch to dark mode');
  }
  syncThemeLabel();
  if (toggle) {
    toggle.addEventListener('click', function () {
      var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem('tb-theme', next); } catch (e) { /* private mode */ }
      syncThemeLabel();
    });
  }

  /* ---------- Mobile navigation ---------- */
  var navToggle = document.getElementById('nav-toggle');
  var header = document.querySelector('.site-header');
  if (navToggle && header) {
    navToggle.addEventListener('click', function () {
      var open = header.classList.toggle('nav-open');
      navToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    var links = header.querySelectorAll('.nav a');
    for (var i = 0; i < links.length; i++) {
      links[i].addEventListener('click', function () {
        header.classList.remove('nav-open');
        navToggle.setAttribute('aria-expanded', 'false');
      });
    }
    document.addEventListener('click', function (ev) {
      if (!header.contains(ev.target) && header.classList.contains('nav-open')) {
        header.classList.remove('nav-open');
        navToggle.setAttribute('aria-expanded', 'false');
      }
    });
  }

  /* ---------- Footer year ---------- */
  var yearEl = document.getElementById('year');
  if (yearEl) yearEl.textContent = String(new Date().getFullYear());

  /* ---------- Copy buttons: <button data-copy="targetId"> ---------- */
  var copyBtns = document.querySelectorAll('[data-copy]');
  for (var c = 0; c < copyBtns.length; c++) {
    (function (btn) {
      btn.addEventListener('click', function () {
        var target = document.getElementById(btn.getAttribute('data-copy'));
        if (!target) return;
        var text = (target.value !== undefined ? target.value : target.textContent) || '';
        var done = function () {
          var original = btn.getAttribute('data-label') || btn.textContent;
          btn.setAttribute('data-label', original);
          btn.textContent = 'Copied';
          setTimeout(function () { btn.textContent = original; }, 1400);
        };
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(done, function () { selectFallback(target); });
        } else {
          selectFallback(target);
        }
      });
    })(copyBtns[c]);
  }
  function selectFallback(target) {
    try {
      target.removeAttribute('readonly');
      target.select();
      document.execCommand('copy');
      target.setAttribute('readonly', 'readonly');
    } catch (e) { /* ignore */ }
  }

  /* ---------- Segmented tab groups: [data-tabs] > button[data-tab] + [data-panel] ---------- */
  var groups = document.querySelectorAll('[data-tabs]');
  for (var g = 0; g < groups.length; g++) {
    (function (group) {
      var buttons = group.querySelectorAll('button[data-tab]');
      for (var b = 0; b < buttons.length; b++) {
        (function (btn) {
          btn.addEventListener('click', function () {
            var name = btn.getAttribute('data-tab');
            for (var i = 0; i < buttons.length; i++) {
              buttons[i].setAttribute('aria-selected', buttons[i] === btn ? 'true' : 'false');
              buttons[i].setAttribute('tabindex', buttons[i] === btn ? '0' : '-1');
            }
            var panels = group.querySelectorAll('[data-panel]');
            for (var p = 0; p < panels.length; p++) {
              var match = panels[p].getAttribute('data-panel') === name;
              panels[p].hidden = !match;
            }
            var ev;
            try { ev = new CustomEvent('tabchange', { detail: { name: name } }); } catch (e) { ev = document.createEvent('Event'); ev.initEvent('tabchange', true, true); }
            group.dispatchEvent(ev);
          });
        })(buttons[b]);
      }
    })(groups[g]);
  }

  /* ---------- Shared formatting helpers ---------- */
  var moneyFmt = null;
  try {
    moneyFmt = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 2 });
  } catch (e) { moneyFmt = null; }

  window.TB = window.TB || {};
  window.TB.money = function (n, digits) {
    if (!isFinite(n)) return '—';
    if (digits !== undefined) {
      try {
        return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', minimumFractionDigits: digits, maximumFractionDigits: digits }).format(n);
      } catch (e) { return '$' + n.toFixed(digits); }
    }
    return moneyFmt ? moneyFmt.format(n) : '$' + n.toFixed(2);
  };
  window.TB.num = function (n, digits) {
    if (!isFinite(n)) return '—';
    try {
      return new Intl.NumberFormat('en-US', { maximumFractionDigits: digits === undefined ? 0 : digits, minimumFractionDigits: digits === undefined ? 0 : digits }).format(n);
    } catch (e) { return String(n); }
  };
  window.TB.val = function (id, fallback) {
    var el = document.getElementById(id);
    if (!el) return fallback === undefined ? 0 : fallback;
    var v = parseFloat(String(el.value).replace(/,/g, ''));
    return isFinite(v) ? v : (fallback === undefined ? 0 : fallback);
  };
  window.TB.on = function (ids, handler) {
    for (var i = 0; i < ids.length; i++) {
      var el = document.getElementById(ids[i]);
      if (!el) continue;
      el.addEventListener('input', handler);
      el.addEventListener('change', handler);
    }
  };

  /* ---------- Gumroad CTA click tracking: GA4 event gumroad_click ---------- */
  function closest(el, selector) {
    if (!el || el.nodeType !== 1) return null;
    if (el.closest) return el.closest(selector);
    var matches = el.matches || el.msMatchesSelector || el.webkitMatchesSelector;
    while (el && el.nodeType === 1) {
      if (matches && matches.call(el, selector)) return el;
      el = el.parentNode;
    }
    return null;
  }
  function gumroadSlug(url) {
    var m = url.pathname.match(/\/l\/([^\/?#]+)/);
    if (!m) return 'store';
    try { return decodeURIComponent(m[1]); } catch (e) { return m[1]; }
  }
  function ctaLocation(link) {
    var explicit = link.getAttribute('data-cta');
    if (explicit) return explicit;
    var holder = closest(link, '[data-cta-location]');
    if (holder) return holder.getAttribute('data-cta-location');
    if (closest(link, '.site-footer, footer')) return 'footer';
    if (closest(link, '.related')) {
      return /(^|\/)index\.html$|^\/$/.test(location.pathname) ? 'home_list' : 'related_list';
    }
    if (closest(link, '.result-cta')) return 'result_below';
    if (closest(link, '.card')) return 'page_card';
    return 'inline';
  }
  document.addEventListener('click', function (ev) {
    var el = ev.target;
    while (el && el.nodeType === 1 && !(el.tagName && el.tagName.toLowerCase() === 'a')) {
      el = el.parentNode;
    }
    if (!el || el.nodeType !== 1 || !el.href) return;
    var url;
    try { url = new URL(el.href, location.href); } catch (e) { return; }
    if (!/(^|\.)hoonnam\.gumroad\.com$/i.test(url.hostname)) return;
    if (typeof gtag !== 'function') return;
    gtag('event', 'gumroad_click', {
      product_name: el.getAttribute('data-product') || gumroadSlug(url),
      cta_location: ctaLocation(el),
      page_path: location.pathname,
      link_url: url.href,
      transport_type: 'beacon'
    });
  }, true);
})();
