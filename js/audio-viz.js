/* Canvas 2D audio visualiser (Web Audio AnalyserNode → frequency bars) for each track.
   Nothing plays until the visitor presses play. The visualiser is only connected when the
   site is served over http(s): browsers mute MediaElementSource for file:// pages. */
(function () {
  'use strict';
  var tracks = document.querySelectorAll('.track');
  if (!tracks.length) return;
  var canServe = /^https?:$/.test(location.protocol);
  var actx = null;

  tracks.forEach(function (track) {
    var audio = track.querySelector('audio');
    var canvas = track.querySelector('canvas');
    var ctx = canvas.getContext('2d');
    var analyser = null, data = null, raf = null;
    var accent = track.getAttribute('data-color') || '#ff5a1f';

    function size() {
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(canvas.clientWidth * dpr);
      canvas.height = Math.round(canvas.clientHeight * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      idle();
    }

    function idle() {
      var w = canvas.clientWidth, h = canvas.clientHeight;
      ctx.clearRect(0, 0, w, h);
      ctx.fillStyle = 'rgba(244,239,230,.18)';
      for (var x = 4; x < w; x += 8) ctx.fillRect(x, h / 2 - 1, 4, 2);
      ctx.fillStyle = '#cfc8bb';
      ctx.font = '500 12px Inter, system-ui, sans-serif';
      ctx.fillText(canServe ? 'Press play to see the spectrum' : 'Spectrum view needs a local server (see README)', 12, 18);
    }

    function frame() {
      var w = canvas.clientWidth, h = canvas.clientHeight;
      analyser.getByteFrequencyData(data);
      ctx.clearRect(0, 0, w, h);
      var bars = Math.min(64, Math.floor(w / 9));
      var step = Math.floor(data.length * 0.7 / bars);
      var bw = w / bars;
      for (var i = 0; i < bars; i++) {
        var v = data[i * step] / 255;
        var bh = Math.max(2, v * (h - 8));
        ctx.fillStyle = accent;
        ctx.globalAlpha = 0.35 + v * 0.65;
        ctx.fillRect(i * bw + 1.5, h - bh, bw - 3, bh);
      }
      ctx.globalAlpha = 1;
      raf = requestAnimationFrame(frame);
    }

    function connect() {
      if (!canServe || analyser) return;
      try {
        actx = actx || new (window.AudioContext || window.webkitAudioContext)();
        var src = actx.createMediaElementSource(audio);
        analyser = actx.createAnalyser();
        analyser.fftSize = 512;
        analyser.smoothingTimeConstant = 0.82;
        data = new Uint8Array(analyser.frequencyBinCount);
        src.connect(analyser); analyser.connect(actx.destination);
      } catch (e) { analyser = null; }
    }

    audio.addEventListener('play', function () {
      connect();
      if (actx && actx.state === 'suspended') actx.resume();
      if (analyser && !raf) frame();
    });
    function halt() { if (raf) cancelAnimationFrame(raf); raf = null; idle(); }
    audio.addEventListener('pause', halt);
    audio.addEventListener('ended', halt);
    if ('ResizeObserver' in window) new ResizeObserver(size).observe(canvas); else window.addEventListener('resize', size);
    size();
  });
})();
