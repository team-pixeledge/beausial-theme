
(function () {
  var root = document.getElementById('ta-template--28746912432356__trending_showcase_Eg6RCb');
  if (!root) return;
  if (root._taCleanup) root._taCleanup();

  var stage = root.querySelector('.ta__stage');
  if (!stage) return;
  var cards = [].slice.call(stage.querySelectorAll('.ta__card'));
  var dots = [].slice.call(root.querySelectorAll('.ta__dot'));
  var n = cards.length;
  if (!n) return;

  var d = root.dataset;
  var autoplay = d.autoplay === 'true';
  var delay = Math.max(1000, parseFloat(d.speed || '2.5') * 1000);
  var pauseHover = d.pauseHover === 'true';
  var swipe = d.swipe === 'true';
  var scale = (parseFloat(d.scale) || 80) / 100;
  var sideOpacity = (parseFloat(d.sideOpacity) || 100) / 100;
  var align = d.align || 'center';
  var sideClick = d.sideClick || 'link';
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  var active = 0, dragDX = 0, timer = null;
  var hovering = false, dragging = false, inView = true, editorPause = false, justDragged = false;
  var startX = 0, startY = 0, pointerDown = false, lockedHoriz = false;
  var VPAD = 28;

  function isMobile() { return window.matchMedia('(max-width: 749px)').matches; }

  function layout() {
    var mobile = isMobile();
    var W = cards[0].offsetWidth;
    if (!W) return;
    var gap = parseFloat(mobile ? d.gapM : d.gapD) || 0;
    var vis = parseInt(mobile ? d.visM : d.visD, 10);
    if (isNaN(vis)) vis = 1;
    var Ws = W * scale;
    var sw = stage.clientWidth;

    var maxH = 0;
    cards.forEach(function (c) { maxH = Math.max(maxH, c.offsetHeight); });
    stage.style.height = (maxH + VPAD * 2) + 'px';

    var halfSpan = W / 2 + vis * (Ws + gap);
    var anchor = sw / 2;
    if (sw >= halfSpan * 2 + 32) {
      if (align === 'left') anchor = halfSpan + 16;
      else if (align === 'right') anchor = sw - halfSpan - 16;
    }

    var half = Math.floor(n / 2);
    cards.forEach(function (c, i) {
      var o = ((i - active + n + half) % n) - half;
      var abs = Math.abs(o);
      var x = 0;
      if (abs >= 1) {
        x = (o < 0 ? -1 : 1) * (W / 2 + gap + Ws / 2 + (abs - 1) * (Ws + gap));
      }
      var tx = anchor - W / 2 + x + dragDX;
      var sc = abs === 0 ? 1 : scale;
      c.style.transform = 'translate3d(' + tx + 'px,-50%,0) scale(' + sc + ')';
      c.style.zIndex = String(20 - abs);
      c.style.opacity = abs === 0 ? '1' : String(sideOpacity);
      var hidden = abs > vis;
      c.classList.toggle('is-hidden', hidden);
      c.classList.toggle('is-active', abs === 0);
      c.setAttribute('aria-hidden', hidden ? 'true' : 'false');
      if (c.tagName === 'A') c.tabIndex = hidden ? -1 : 0;
    });

    dots.forEach(function (dot, i) { dot.classList.toggle('is-active', i === active); });
  }

  function go(i) {
    active = ((i % n) + n) % n;
    dragDX = 0;
    layout();
    start();
  }

  function stop() { if (timer) { clearInterval(timer); timer = null; } }
  function start() {
    stop();
    if (!autoplay || n < 2 || reduced) return;
    timer = setInterval(function () {
      if (!root.isConnected) { cleanup(); return; }
      if (hovering || dragging || !inView || editorPause || document.hidden) return;
      go(active + 1);
    }, delay);
  }

  /* Arrows & dots */
  var prev = root.querySelector('.ta__arrow--prev');
  var next = root.querySelector('.ta__arrow--next');
  if (prev) prev.addEventListener('click', function () { go(active - 1); });
  if (next) next.addEventListener('click', function () { go(active + 1); });
  dots.forEach(function (dot, i) { dot.addEventListener('click', function () { go(i); }); });

  /* Swipe / drag */
  function stepWidth() { return cards[0].offsetWidth * scale + (parseFloat(isMobile() ? d.gapM : d.gapD) || 0); }

  function onDown(e) {
    if (!swipe || n < 2) return;
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    pointerDown = true; lockedHoriz = false;
    startX = e.clientX; startY = e.clientY; dragDX = 0;
  }
  function onMove(e) {
    if (!pointerDown) return;
    var dx = e.clientX - startX, dy = e.clientY - startY;
    if (!lockedHoriz) {
      if (Math.abs(dx) > 7 && Math.abs(dx) > Math.abs(dy)) {
        lockedHoriz = true; dragging = true;
        stage.classList.add('is-dragging');
        try { stage.setPointerCapture(e.pointerId); } catch (err) {}
      } else if (Math.abs(dy) > 10) { pointerDown = false; return; }
      else return;
    }
    dragDX = dx;
    layout();
  }
  function onUp() {
    if (!pointerDown) return;
    pointerDown = false;
    if (!lockedHoriz) return;
    var dx = dragDX;
    dragging = false; lockedHoriz = false;
    stage.classList.remove('is-dragging');
    justDragged = true;
    setTimeout(function () { justDragged = false; }, 60);
    var steps = Math.round(Math.abs(dx) / stepWidth());
    if (Math.abs(dx) > 40 && steps < 1) steps = 1;
    if (steps > 0) go(active + (dx < 0 ? steps : -steps));
    else { dragDX = 0; layout(); start(); }
  }
  stage.addEventListener('pointerdown', onDown);
  stage.addEventListener('pointermove', onMove);
  stage.addEventListener('pointerup', onUp);
  stage.addEventListener('pointercancel', onUp);

  stage.addEventListener('click', function (e) {
    if (justDragged) { e.preventDefault(); e.stopPropagation(); return; }
    if (sideClick === 'center') {
      var card = e.target.closest('.ta__card');
      var idx = cards.indexOf(card);
      if (card && idx !== active && idx > -1) { e.preventDefault(); go(idx); }
    }
  }, true);

  stage.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') go(active - 1);
    if (e.key === 'ArrowRight') go(active + 1);
  });

  /* Pause on hover / focus */
  if (pauseHover) {
    root.addEventListener('mouseenter', function () { hovering = true; });
    root.addEventListener('mouseleave', function () { hovering = false; });
  }
  root.addEventListener('focusin', function () { hovering = true; });
  root.addEventListener('focusout', function () { hovering = false; });

  /* In-view + entrance */
  var io = null;
  if ('IntersectionObserver' in window) {
    io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        inView = en.isIntersecting;
        if (en.isIntersecting) root.classList.add('is-visible');
      });
    }, { threshold: 0.15 });
    io.observe(root);
  } else { root.classList.add('is-visible'); }

  /* Resize / image load */
  var ro = null;
  if ('ResizeObserver' in window) {
    ro = new ResizeObserver(function () { layout(); });
    ro.observe(stage);
  }
  function onResize() { layout(); }
  window.addEventListener('resize', onResize);
  [].forEach.call(root.querySelectorAll('.ta__img'), function (im) {
    if (im.tagName === 'IMG' && !im.complete) im.addEventListener('load', layout);
  });

  /* Theme editor support */
  function onBlockSelect(e) {
    if (!root.contains(e.target)) return;
    var card = e.target.closest('.ta__card');
    var idx = cards.indexOf(card);
    editorPause = true;
    if (idx > -1) go(idx);
  }
  function onBlockDeselect(e) { if (root.contains(e.target)) { editorPause = false; } }
  document.addEventListener('shopify:block:select', onBlockSelect);
  document.addEventListener('shopify:block:deselect', onBlockDeselect);

  function cleanup() {
    stop();
    if (io) io.disconnect();
    if (ro) ro.disconnect();
    window.removeEventListener('resize', onResize);
    document.removeEventListener('shopify:block:select', onBlockSelect);
    document.removeEventListener('shopify:block:deselect', onBlockDeselect);
  }
  root._taCleanup = cleanup;

  /* Init */
  root.classList.add('is-init');
  layout();
  requestAnimationFrame(function () {
    requestAnimationFrame(function () { root.classList.remove('is-init'); layout(); });
  });
  start();
})();
