/* Canvas 2D before/after comparison tool.
   Draws the "after" image, clips the "before" image to the left of a draggable divider,
   and renders the handle + labels on the canvas. Works with mouse, touch (pointer events)
   and keyboard (← → Home End on the focused canvas, or the range slider). */
(function () {
  'use strict';
  var wrap = document.getElementById('compare');
  if (!wrap) return;
  var canvas = wrap.querySelector('canvas');
  var ctx = canvas.getContext('2d');
  var slider = document.getElementById('compare-range');
  var pairButtons = document.querySelectorAll('[data-pair]');
  var before = new Image(), after = new Image();
  var split = 0.5, loaded = 0, dragging = false, cssW = 0, cssH = 0;

  function load(pairBtn) {
    loaded = 0;
    before = new Image(); after = new Image();
    before.onload = after.onload = function () { if (++loaded === 2) { resize(); } };
    before.src = pairBtn.getAttribute('data-before');
    after.src = pairBtn.getAttribute('data-after');
    canvas.setAttribute('aria-label', pairBtn.getAttribute('data-label'));
    pairButtons.forEach(function (b) { b.setAttribute('aria-pressed', String(b === pairBtn)); });
  }

  function resize() {
    if (loaded < 2) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    cssW = wrap.clientWidth;
    cssH = cssW * (after.naturalHeight / after.naturalWidth); // keep aspect ratio
    canvas.width = Math.round(cssW * dpr);
    canvas.height = Math.round(cssH * dpr);
    canvas.style.height = cssH + 'px';
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    draw();
  }

  function label(text, x, y, align) {
    ctx.font = '600 13px Inter, system-ui, sans-serif';
    var w = ctx.measureText(text).width + 20;
    var bx = align === 'right' ? x - w : x;
    ctx.fillStyle = 'rgba(20,20,22,.72)';
    ctx.beginPath();
    if (ctx.roundRect) ctx.roundRect(bx, y, w, 28, 14); else ctx.rect(bx, y, w, 28);
    ctx.fill();
    ctx.fillStyle = '#f4efe6';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, bx + 10, y + 14);
  }

  function draw() {
    if (loaded < 2) return;
    var w = cssW, h = cssH;
    var x = Math.round(w * split);
    ctx.clearRect(0, 0, w, h);
    ctx.drawImage(after, 0, 0, w, h);
    ctx.save();
    ctx.beginPath(); ctx.rect(0, 0, x, h); ctx.clip();
    ctx.drawImage(before, 0, 0, w, h);
    ctx.restore();
    // divider + handle
    ctx.fillStyle = '#f4efe6';
    ctx.fillRect(x - 1, 0, 2, h);
    ctx.beginPath(); ctx.arc(x, h / 2, 20, 0, Math.PI * 2);
    ctx.fillStyle = '#ff5a1f'; ctx.fill();
    ctx.lineWidth = 2; ctx.strokeStyle = '#141416'; ctx.stroke();
    ctx.fillStyle = '#141416';
    ctx.beginPath(); ctx.moveTo(x - 6, h / 2); ctx.lineTo(x - 1, h / 2 - 6); ctx.lineTo(x - 1, h / 2 + 6); ctx.fill();
    ctx.beginPath(); ctx.moveTo(x + 6, h / 2); ctx.lineTo(x + 1, h / 2 - 6); ctx.lineTo(x + 1, h / 2 + 6); ctx.fill();
    label('BEFORE', 12, 12, 'left');
    label('AFTER', w - 12, 12, 'right');
  }

  function setSplit(v) {
    split = Math.max(0, Math.min(1, v));
    slider.value = Math.round(split * 100);
    slider.setAttribute('aria-valuetext', Math.round(split * 100) + '% before image shown');
    draw();
  }

  function fromPointer(e) {
    var r = canvas.getBoundingClientRect();
    setSplit((e.clientX - r.left) / r.width);
  }

  canvas.addEventListener('pointerdown', function (e) { dragging = true; canvas.setPointerCapture(e.pointerId); fromPointer(e); });
  canvas.addEventListener('pointermove', function (e) { if (dragging) fromPointer(e); });
  canvas.addEventListener('pointerup', function () { dragging = false; });
  canvas.addEventListener('pointercancel', function () { dragging = false; });
  canvas.addEventListener('keydown', function (e) {
    var step = e.shiftKey ? 0.1 : 0.02;
    if (e.key === 'ArrowLeft') { setSplit(split - step); e.preventDefault(); }
    if (e.key === 'ArrowRight') { setSplit(split + step); e.preventDefault(); }
    if (e.key === 'Home') { setSplit(0); e.preventDefault(); }
    if (e.key === 'End') { setSplit(1); e.preventDefault(); }
  });
  slider.addEventListener('input', function () { setSplit(slider.value / 100); });
  pairButtons.forEach(function (b) { b.addEventListener('click', function () { load(b); }); });
  if ('ResizeObserver' in window) new ResizeObserver(resize).observe(wrap);
  else window.addEventListener('resize', resize);

  load(pairButtons[0]);
})();
