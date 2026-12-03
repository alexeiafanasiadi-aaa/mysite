/* Shared behaviour for every page: mobile menu, motion toggle, scroll reveals. */
(function () {
  'use strict';
  var root = document.documentElement;

  /* ---- mobile menu ---- */
  var toggle = document.querySelector('.menu-toggle');
  var nav = document.getElementById('site-nav');
  if (toggle && nav) {
    var setOpen = function (open) {
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
      nav.classList.toggle('is-open', open);
    };
    toggle.addEventListener('click', function () {
      setOpen(toggle.getAttribute('aria-expanded') !== 'true');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('is-open')) { setOpen(false); toggle.focus(); }
    });
    window.matchMedia('(min-width: 981px)').addEventListener('change', function (mq) { if (mq.matches) setOpen(false); });
  }

  /* ---- motion toggle ---- */
  var motionBtn = document.querySelector('.motion-toggle');
  function syncMotionBtn() {
    if (!motionBtn) return;
    var reduced = root.classList.contains('reduce-motion');
    motionBtn.setAttribute('aria-pressed', String(reduced));
    motionBtn.querySelector('.label').textContent = reduced ? 'Motion off' : 'Motion on';
  }
  if (motionBtn) {
    syncMotionBtn();
    motionBtn.addEventListener('click', function () {
      var reduce = !root.classList.contains('reduce-motion');
      root.classList.toggle('reduce-motion', reduce);
      root.classList.toggle('motion-on', !reduce);
      try { localStorage.setItem('aa-motion', reduce ? 'reduce' : 'full'); } catch (e) { /* ignore */ }
      syncMotionBtn();
      document.dispatchEvent(new CustomEvent('motionchange', { detail: { reduced: reduce } }));
      if (reduce) document.querySelectorAll('.reveal').forEach(function (el) { el.classList.add('is-visible'); });
    });
  }

  /* ---- light / dark theme toggle ---- */
  var themeBtn = document.querySelector('.theme-toggle');
  var themeMeta = document.querySelector('meta[name="theme-color"]');
  function syncTheme() {
    var dark = root.getAttribute('data-theme') === 'dark';
    if (themeBtn) {
      themeBtn.setAttribute('aria-pressed', String(dark));
      themeBtn.setAttribute('aria-label', dark ? 'Switch to light theme' : 'Switch to dark theme');
    }
    if (themeMeta) themeMeta.setAttribute('content', dark ? '#111113' : '#f4efe6');
  }
  syncTheme();
  if (themeBtn) themeBtn.addEventListener('click', function () {
    var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try { localStorage.setItem('aa-theme', next); } catch (e) { /* ignore */ }
    syncTheme();
  });

  /* ---- scroll reveal (subtle; content is never hidden without JS) ---- */
  var items = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window) || window.MMS.reducedMotion()) {
    items.forEach(function (el) { el.classList.add('is-visible'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) { entry.target.classList.add('is-visible'); io.unobserve(entry.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(function (el, i) {
      el.style.transitionDelay = Math.min(i % 4, 3) * 70 + 'ms';
      io.observe(el);
    });
  }

  /* ---- only one media element plays at a time; nothing autoplays ---- */
  document.addEventListener('play', function (e) {
    document.querySelectorAll('audio, video').forEach(function (m) { if (m !== e.target) m.pause(); });
  }, true);

  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();
})();
