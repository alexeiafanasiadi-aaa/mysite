/* Home page hero: Canvas 2D "signal field" — layered sine waves (image / video / audio / 3D
   strands) that bend toward the pointer. Pauses when off-screen, when the tab is hidden,
   and shows a still frame when motion is reduced. */
(function () {
  'use strict';
  var canvas = document.getElementById('hero-canvas');
  if (!canvas) return;
  var ctx = canvas.getContext('2d');
  var colors = ['#ff5a1f', '#f4efe6', '#2855ff', '#f6c343'];
  var w = 0, h = 0, t = 0, raf = null, visible = true;
  var pointer = { x: 0.5, y: 0.5, tx: 0.5, ty: 0.5 };

  function resize() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    w = canvas.clientWidth; h = canvas.clientHeight;
    canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    draw();
  }

  function draw() {
    ctx.fillStyle = '#141416';
    ctx.fillRect(0, 0, w, h);
    pointer.x += (pointer.tx - pointer.x) * 0.06;
    pointer.y += (pointer.ty - pointer.y) * 0.06;
    for (var layer = 0; layer < 4; layer++) {
      for (var k = 0; k < 6; k++) {
        ctx.beginPath();
        var amp = h * (0.05 + 0.02 * k) * (1 + pointer.y * 0.8);
        var off = h * (0.3 + layer * 0.12) + k * 3;
        for (var x = 0; x <= w; x += 6) {
          var nx = x / w;
          var pull = Math.exp(-Math.pow((nx - pointer.x) * 4, 2)) * h * 0.08 * (pointer.y - 0.5);
          var y = off + Math.sin(nx * (6 + layer) + t * (0.6 + layer * 0.15) + k * 0.25) * amp * 0.5 + pull;
          if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.strokeStyle = colors[layer];
        ctx.globalAlpha = 0.16 + k * 0.1;
        ctx.lineWidth = 1.2;
        ctx.stroke();
      }
    }
    ctx.globalAlpha = 1;
  }

  function loop() {
    t += 0.016;
    draw();
    raf = requestAnimationFrame(loop);
  }
  function start() { if (!raf && visible && !document.hidden && !window.MMS.reducedMotion()) raf = requestAnimationFrame(loop); }
  function stop() { if (raf) cancelAnimationFrame(raf); raf = null; }

  canvas.addEventListener('pointermove', function (e) {
    var r = canvas.getBoundingClientRect();
    pointer.tx = (e.clientX - r.left) / r.width;
    pointer.ty = (e.clientY - r.top) / r.height;
    if (!raf) draw();
  });
  canvas.addEventListener('pointerleave', function () { pointer.tx = 0.5; pointer.ty = 0.5; });

  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (en) { visible = en[0].isIntersecting; visible ? start() : stop(); }).observe(canvas);
  }
  document.addEventListener('visibilitychange', function () { document.hidden ? stop() : start(); });
  document.addEventListener('motionchange', function (e) { e.detail.reduced ? stop() : start(); });
  if ('ResizeObserver' in window) new ResizeObserver(resize).observe(canvas); else window.addEventListener('resize', resize);
  resize();
  start();
})();
