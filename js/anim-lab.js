/* Animation page: Canvas 2D "squash & stretch lab".
   A ball bounces on a loop; visitors change the squash amount and the easing curve
   to see how the principles in the showcased animation work. Starts paused. */
(function () {
  'use strict';
  var canvas = document.getElementById('lab-canvas');
  if (!canvas) return;
  var ctx = canvas.getContext('2d');
  var playBtn = document.getElementById('lab-play');
  var squashIn = document.getElementById('lab-squash');
  var easeSel = document.getElementById('lab-ease');
  var w = 0, h = 0, t = 0.35, raf = null, last = 0;

  var eases = {
    gravity: function (p) { return 4 * p * (1 - p); },                      // physical parabola
    linear: function (p) { return 1 - Math.abs(2 * p - 1); },               // robotic, no easing
    sine: function (p) { return Math.sin(Math.PI * p); }                     // softer arc
  };

  function size() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    w = canvas.clientWidth; h = canvas.clientHeight;
    canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    draw();
  }

  function draw() {
    var ground = h - 40, r = Math.min(34, h * 0.1);
    var p = t % 1;
    var height = eases[easeSel.value](p);
    var amount = squashIn.value / 100;
    var speed = Math.abs(1 - 2 * p);
    var sy = 1 + amount * 0.6 * Math.pow(speed, 4);       // stretch while falling fast
    if (p < 0.05 || p > 0.95) sy = 1 - amount * 0.45;      // squash on contact
    var sx = 1 / sy;                                       // keep volume
    var x = w / 2, y = ground - r * sy - height * (h - 120);

    ctx.fillStyle = '#141416'; ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = '#55555d'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(24, ground); ctx.lineTo(w - 24, ground); ctx.stroke();
    // ghost spacing chart: shows how easing changes the spacing between frames
    for (var i = 0; i <= 12; i++) {
      var gp = i / 12, gy = ground - r - eases[easeSel.value](gp) * (h - 120);
      ctx.fillStyle = 'rgba(244,239,230,.25)';
      ctx.beginPath(); ctx.arc(60, gy, 4, 0, Math.PI * 2); ctx.fill();
    }
    ctx.fillStyle = '#cfc8bb'; ctx.font = '500 12px Inter, system-ui, sans-serif';
    ctx.fillText('spacing', 40, 24);
    // shadow
    var sh = 1 - height * 0.7;
    ctx.fillStyle = 'rgba(244,239,230,.15)';
    ctx.beginPath(); ctx.ellipse(x, ground + 6, r * 1.2 * sh, 5 * sh, 0, 0, Math.PI * 2); ctx.fill();
    // ball
    ctx.save(); ctx.translate(x, y); ctx.scale(sx, sy);
    ctx.beginPath(); ctx.arc(0, 0, r, 0, Math.PI * 2);
    ctx.fillStyle = '#ff5a1f'; ctx.fill();
    ctx.lineWidth = 2 / Math.max(sx, sy); ctx.strokeStyle = '#f4efe6'; ctx.stroke();
    ctx.restore();
  }

  function loop(now) {
    var dt = last ? (now - last) / 1000 : 0; last = now;
    t += dt * 0.9;
    draw();
    raf = requestAnimationFrame(loop);
  }
  function play() { last = 0; raf = requestAnimationFrame(loop); playBtn.setAttribute('aria-pressed', 'true'); playBtn.querySelector('.label').textContent = 'Pause'; }
  function pause() { if (raf) cancelAnimationFrame(raf); raf = null; playBtn.setAttribute('aria-pressed', 'false'); playBtn.querySelector('.label').textContent = 'Play'; }

  playBtn.addEventListener('click', function () { raf ? pause() : play(); });
  squashIn.addEventListener('input', draw);
  easeSel.addEventListener('change', draw);
  document.addEventListener('visibilitychange', function () { if (document.hidden) pause(); });
  if ('ResizeObserver' in window) new ResizeObserver(size).observe(canvas); else window.addEventListener('resize', size);
  size();
})();
