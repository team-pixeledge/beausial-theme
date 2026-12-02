
(function () {
  'use strict';








  function initAnnouncementBar(barId) {
    var bar = document.getElementById(barId);
    if (!bar) return;








    var mode        = bar.dataset.mode;
    var dismissKey  = bar.dataset.dismissKey;
    var dismissMode = bar.dataset.dismissMode;








    /* ── Dismiss ─────────────────────────────── */
    if ('false' === 'true') {
      var isDismissed = false;
      if (dismissMode === 'local') {
        isDismissed = localStorage.getItem(dismissKey);
      } else if (dismissMode === 'session') {
        isDismissed = sessionStorage.getItem(dismissKey);
      }
      /* "page" mode: no storage check — always show on fresh load */




      if (isDismissed) {
        bar.classList.add('ab--hidden');
        return;
      }
    }




    var closeBtn = bar.querySelector('[data-close]');
    if (closeBtn) {
      closeBtn.addEventListener('click', function () {
        bar.classList.add('ab--hidden');
        if (dismissMode === 'local') {
          localStorage.setItem(dismissKey, '1');
        } else if (dismissMode === 'session') {
          sessionStorage.setItem(dismissKey, '1');
        }
        /* "page" mode: no storage write — reappears on page reload */
      });
    }








    /* ── Marquee: CSS-only, just init countdowns ─ */
    if (mode === 'marquee') { initCountdowns(bar); return; }








    /* ── Slide / Fade ────────────────────────── */
    var slidesEl   = bar.querySelector('[data-slides]');
    var dots       = bar.querySelectorAll('[data-dot]');
    var prevBtn    = bar.querySelector('.ab__nav-prev');
    var nextBtn    = bar.querySelector('.ab__nav-next');
    var slides     = slidesEl ? slidesEl.querySelectorAll('.ab__slide') : [];
    var total      = slides.length;








    if (total <= 1) { initCountdowns(bar); return; }








    var current   = 0;
    var apTimer   = null;
    var autoplay  = bar.dataset.autoplay === 'true';
    var delay     = parseInt(bar.dataset.autoplaySpeed, 10) || 4000;
    var transMs   = parseInt(bar.dataset.slideSpeed, 10) || 500;
    var isFade    = mode === 'fade';








    function goTo(n) {
      if (isFade) {
        slides[current].classList.remove('is-active');
        slides[n].classList.add('is-active');
      } else {
        slidesEl.style.transform = 'translateX(-' + (n * 100) + '%)';
      }
      if (dots.length) { dots[current].classList.remove('is-active'); dots[n].classList.add('is-active'); }
      current = n;
    }








    function next() { goTo((current + 1) % total); }
    function prev() { goTo((current - 1 + total) % total); }








    if (prevBtn) prevBtn.addEventListener('click', function () { prev(); resetAp(); });
    if (nextBtn) nextBtn.addEventListener('click', function () { next(); resetAp(); });
    [].forEach.call(dots, function (d) {
      d.addEventListener('click', function () { goTo(parseInt(d.dataset.dot, 10)); resetAp(); });
    });








    /* Swipe */
    var tx = 0;
    bar.addEventListener('touchstart', function (e) { tx = e.touches[0].clientX; }, { passive: true });
    bar.addEventListener('touchend',   function (e) {
      var dx = tx - e.changedTouches[0].clientX;
      if (Math.abs(dx) > 40) { dx > 0 ? next() : prev(); resetAp(); }
    });








    function startAp() { if (!autoplay) return; apTimer = setInterval(next, delay); }
    function resetAp() { clearInterval(apTimer); if (autoplay) startAp(); }bar.addEventListener('mouseenter', function () { clearInterval(apTimer); });
    bar.addEventListener('mouseleave', function () { if (autoplay) startAp(); });startAp();
    initCountdowns(bar);
  }








  /* ── Countdown timers ────────────────────── */
  function initCountdowns(bar) {
    var countdowns = bar.querySelectorAll('[data-countdown]');
    [].forEach.call(countdowns, function (el) {
      var dateStr = el.getAttribute('data-countdown');
      if (!dateStr) return;
      /* Ensure ISO format parses correctly across browsers */
      var target  = new Date(dateStr.replace(' ', 'T')).getTime();
      if (isNaN(target)) { el.textContent = 'Invalid date'; return; }
      var expired = el.getAttribute('data-expired-text') || '00:00:00';




      /* Clear any previous interval on this element */
      if (el._abTimer) clearInterval(el._abTimer);




      function tick() {
        var diff = target - Date.now();
        if (diff <= 0) { el.textContent = expired; clearInterval(el._abTimer); return; }
        var pad = function (n) { return String(n).padStart(2, '0'); };
        var sep = '<span class="ab__countdown-sep">:</span>';
        var d   = Math.floor(diff / 86400000);
        var h   = Math.floor((diff % 86400000) / 3600000);
        var m   = Math.floor((diff % 3600000) / 60000);
        var s   = Math.floor((diff % 60000) / 1000);
        el.innerHTML = (d > 0 ? pad(d) + sep : '') + pad(h) + sep + pad(m) + sep + pad(s);
      }
      tick();
      el._abTimer = setInterval(tick, 1000);
    });
  }








  /* ── Boot ────────────────────────────────── */
  var BAR_ID = 'announcement-bar-sections--28746906468580__marquee_announcement_bar_Uf6b8Y';
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { initAnnouncementBar(BAR_ID); });
  } else {
    initAnnouncementBar(BAR_ID);
  }
  /* Theme editor live reload */
  document.addEventListener('shopify:section:load', function (e) {
    if (e.detail.sectionId === 'sections--28746906468580__marquee_announcement_bar_Uf6b8Y') initAnnouncementBar(BAR_ID);
  });
})();
