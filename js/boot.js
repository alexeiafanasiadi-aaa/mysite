/* Runs in <head> before first paint: marks JS as available and applies the
   motion preference (saved choice → otherwise the OS "reduce motion" setting). */
(function () {
  var root = document.documentElement;
  root.classList.add('js');
  var saved = null;
  try { saved = localStorage.getItem('aa-motion'); } catch (e) { /* storage blocked */ }
  var osReduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (saved === 'reduce' || (saved !== 'full' && osReduce)) root.classList.add('reduce-motion');
  if (saved === 'full') root.classList.add('motion-on');
  var theme = null;
  try { theme = localStorage.getItem('aa-theme'); } catch (e) { /* storage blocked */ }
  if (!theme) theme = window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  root.setAttribute('data-theme', theme);
  window.MMS = {
    reducedMotion: function () { return root.classList.contains('reduce-motion'); }
  };
})();
