/* Accessible full-window image viewer for the gallery.
   Open: click / Enter / Space on a thumbnail. Close: × button, Esc, or click on the backdrop.
   ← → (buttons, keys or swipe) move between images. Original aspect ratio is kept (object-fit: contain). */
(function () {
  'use strict';
  var triggers = Array.prototype.slice.call(document.querySelectorAll('[data-lightbox]'));
  var box = document.getElementById('lightbox');
  if (!triggers.length || !box) return;

  var img = box.querySelector('.lb-stage img');
  var caption = box.querySelector('.lb-caption');
  var counter = box.querySelector('.lb-count');
  var closeBtn = box.querySelector('.lb-close');
  var prevBtn = box.querySelector('.lb-prev');
  var nextBtn = box.querySelector('.lb-next');
  var index = 0, lastFocus = null;

  function show(i) {
    index = (i + triggers.length) % triggers.length;
    var t = triggers[index];
    img.style.opacity = '0';
    img.onload = function () { img.style.opacity = '1'; };
    img.src = t.getAttribute('data-full');
    img.alt = t.querySelector('img').alt;
    caption.textContent = t.getAttribute('data-caption') || '';
    counter.textContent = (index + 1) + ' / ' + triggers.length;
  }

  function open(i) {
    lastFocus = document.activeElement;
    show(i);
    box.hidden = false;
    // next frame so the CSS transition runs
    requestAnimationFrame(function () {
      box.classList.add('is-open');
      closeBtn.focus(); // focus once the dialog is visible
    });
    document.body.classList.add('no-scroll');
  }

  function close() {
    box.classList.remove('is-open');
    document.body.classList.remove('no-scroll');
    setTimeout(function () { box.hidden = true; img.removeAttribute('src'); }, 320);
    if (lastFocus) lastFocus.focus();
  }

  triggers.forEach(function (t, i) {
    t.addEventListener('click', function () { open(i); });
  });
  closeBtn.addEventListener('click', close);
  prevBtn.addEventListener('click', function () { show(index - 1); });
  nextBtn.addEventListener('click', function () { show(index + 1); });
  box.addEventListener('click', function (e) {
    if (e.target === box || e.target.classList.contains('lb-stage')) close();
  });

  document.addEventListener('keydown', function (e) {
    if (box.hidden) return;
    if (e.key === 'Escape') { e.preventDefault(); close(); }
    else if (e.key === 'ArrowLeft') show(index - 1);
    else if (e.key === 'ArrowRight') show(index + 1);
    else if (e.key === 'Tab') { // keep focus inside the dialog
      var f = [closeBtn, prevBtn, nextBtn];
      var pos = f.indexOf(document.activeElement);
      e.preventDefault();
      f[(pos + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus();
    }
  });

  // swipe on touch screens
  var startX = null;
  box.addEventListener('touchstart', function (e) { startX = e.touches[0].clientX; }, { passive: true });
  box.addEventListener('touchend', function (e) {
    if (startX === null) return;
    var dx = e.changedTouches[0].clientX - startX;
    if (Math.abs(dx) > 50) show(index + (dx < 0 ? 1 : -1));
    startX = null;
  });
})();
