(function () {
  var root = document.documentElement;

  /* Scale each canvas (desktop 1024px, phone 320px) within limits, then spread its contents across any extra width */
  function zoom() {
    var w = root.clientWidth || innerWidth;
    var zd = Math.min(Math.max(w / 1024, 0.75), 1.25), zm = Math.min(Math.max(w / 320, 1), 1.4);
    root.style.setProperty('--zd', zd);
    root.style.setProperty('--sxd', Math.max(1, w / zd / 1024));
    root.style.setProperty('--zm', zm);
    root.style.setProperty('--sxm', Math.max(1, w / zm / 320));
    root.style.setProperty('--vhd', innerHeight / zd);   // window height in desktop-canvas units
    root.style.setProperty('--vhm', innerHeight / zm);   // window height in phone-canvas units
    var hl = innerHeight * 0.07;   // homepage: everything sits a little above the window's centre
    root.style.setProperty('--hl', hl + 'px');
    root.style.setProperty('--hld', hl / zd);
    root.style.setProperty('--pshift', ((innerHeight / 2 - hl) / zm - 346) + 'px');   // phone popups follow the wordmark
  }
  zoom();
  addEventListener('resize', zoom);

  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* menu: the folder opens into the site menu; click again (or Esc) to close it */
  document.querySelectorAll('.nav-tog').forEach(function (b) {
    b.addEventListener('click', function () {
      var nav = b.closest('.topnav'), open = !nav.classList.contains('open');
      nav.classList.toggle('open', open);
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  });
  addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    document.querySelectorAll('.topnav.open').forEach(function (n) {
      n.classList.remove('open');
      n.querySelector('.nav-tog').setAttribute('aria-expanded', 'false');
    });
  });
  var EASE = { 'ease-out': 'ease-out', 'ease-in': 'ease-in', 'ease-both': 'ease-in-out', 'linear': 'linear', 'ease': 'ease' };

  function layerOf(el) { return el.closest('.pg-m, .fx-m') ? 'm' : 'd'; }
  function inLayer(layer, wid) {
    var sel = layer === 'm' ? '.pg-m [data-wid="' + wid + '"], .fx-m [data-wid="' + wid + '"]'
                            : '.pg-d [data-wid="' + wid + '"], .fx-d [data-wid="' + wid + '"]';
    return document.querySelectorAll(sel);
  }
  function state(s, end) {
    var k = {};
    if (s.use_opacity) k.opacity = ((end ? s.opacity : s.from_opacity) / 100);
    if (s.use_scale) k.scale = String((end ? s.scale : s.from_scale) / 100);
    if (s.use_move) k.translate = end ? (s.dx || 0) + 'px ' + (s.dy || 0) + 'px' : '0px 0px';
    return k;
  }
  function finish(el, s) {
    if (s.use_opacity && s.opacity === 0) el.classList.add('is-gone');
    else el.classList.remove('is-gone');
  }

  /* Load and click animations */
  document.querySelectorAll('[data-anim]').forEach(function (el) {
    var anims;
    try { anims = JSON.parse(el.getAttribute('data-anim')); } catch (e) { return; }
    anims.forEach(function (a) {
      var s = a.steps[0];
      if (!s) return;
      var opts = { duration: reduce ? 1 : (s.duration || 0.3) * 1000, delay: reduce ? 0 : (s.delay || 0) * 1000,
                   easing: EASE[s.acceleration] || 'ease', fill: 'both' };
      if (a.type === 'load') {
        el.animate([state(s, false), state(s, true)], opts);
      } else if (a.type === 'click') {
        var played = false;
        var go = function (e) {
          if (e) e.preventDefault();
          var from = state(s, played), to = state(s, !played);
          if (!played) { from = {}; for (var k in to) from[k] = getComputedStyle(el)[k]; }
          el.classList.remove('is-gone');
          var an = el.animate([from, to], { duration: opts.duration, easing: opts.easing, fill: 'forwards' });
          var target = played ? null : s;
          an.onfinish = function () { if (target) finish(el, target); };
          played = !played;
        };
        var triggers = a.trigger && a.trigger.length ? a.trigger : [el.getAttribute('data-wid')];
        triggers.forEach(function (wid) {
          inLayer(layerOf(el), wid).forEach(function (t) {
            t.addEventListener('click', function (e) {
              if (t.tagName === 'A' && t.getAttribute('href')) return; // real links still navigate
              go(e);
            });
          });
        });
      }
    });
  });

  /* Popup windows: X / OK-style buttons close them, links open, drag by the title bar */
  var topZ = 1000;
  document.querySelectorAll('.w-popup').forEach(function (win) {
    win.querySelectorAll('[data-close]').forEach(function (b) {
      b.addEventListener('click', function (e) {
        e.preventDefault();
        win.getAnimations().forEach(function (a) { a.commitStyles && a.commitStyles(); a.cancel(); });
        win.classList.add('is-closing');
        setTimeout(function () { win.classList.add('is-gone'); }, 260);
      });
    });
    win.addEventListener('pointerdown', function () { win.style.zIndex = ++topZ; });
    var bar = win.querySelector('.pp-drag');
    var start = null;
    bar.addEventListener('pointerdown', function (e) {
      var r = win.getBoundingClientRect();
      var scale = r.width / win.offsetWidth || 1;      // canvas zoom
      start = { x: e.clientX, y: e.clientY, dx: parseFloat(win.dataset.dx || 0), dy: parseFloat(win.dataset.dy || 0), s: scale };
      bar.setPointerCapture(e.pointerId);
      win.classList.add('is-dragging');
    });
    bar.addEventListener('pointermove', function (e) {
      if (!start) return;
      var dx = start.dx + (e.clientX - start.x) / start.s, dy = start.dy + (e.clientY - start.y) / start.s;
      win.dataset.dx = dx; win.dataset.dy = dy;
      win.style.marginLeft = dx + 'px'; win.style.marginTop = dy + 'px';
    });
    function end() { start = null; win.classList.remove('is-dragging'); }
    bar.addEventListener('pointerup', end);
    bar.addEventListener('pointercancel', end);
  });

  /* Slideshows */
  document.querySelectorAll('.w-ss').forEach(function (ss) {
    var track = ss.querySelector('.ss-track');
    var slides = ss.querySelectorAll('.ss-slide');
    var dots = ss.querySelectorAll('.ss-dots button');
    var n = slides.length, i = 0;
    function show(k) {
      i = (k + n) % n;
      track.style.transform = 'translateX(' + (-100 * i) + '%)';
      dots.forEach(function (d, j) { d.setAttribute('aria-current', j === i ? 'true' : 'false'); });
      var near = slides[(i + 1) % n].querySelector('img');
      if (near) near.loading = 'eager';
    }
    ss.querySelector('.ss-prev').addEventListener('click', function () { show(i - 1); });
    ss.querySelector('.ss-next').addEventListener('click', function () { show(i + 1); });
    slides.forEach(function (s) { s.addEventListener('click', function () { show(i + 1); }); });
    dots.forEach(function (d, j) { d.addEventListener('click', function () { show(j); }); });
    var x0 = null;
    ss.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    ss.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 40) show(i + (dx < 0 ? 1 : -1));
    });
    show(0);
  });

  /* Scroll-driven image sequence (CV portrait) */
  document.querySelectorAll('.w-shots').forEach(function (el) {
    var frames = JSON.parse(el.getAttribute('data-frames'));
    var speed = parseFloat(el.getAttribute('data-speed')) || 0.15;
    var img = el.querySelector('img');
    frames.forEach(function (f) { var i = new Image(); i.src = f; });
    var last = -1;
    function tick() {
      var k = Math.floor((scrollY * speed) / 6) % frames.length;
      if (k !== last) { img.src = frames[k]; last = k; }
    }
    addEventListener('scroll', tick, { passive: true });
    tick();
  });

  /* Videos: tap to pause / play */
  document.querySelectorAll('.w-video video').forEach(function (v) {
    v.addEventListener('click', function () { if (v.paused) v.play(); else v.pause(); });
    if (reduce) v.pause();
  });
})();
