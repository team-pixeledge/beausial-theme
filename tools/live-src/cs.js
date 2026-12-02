
  (function () {
    var root = document.getElementById('cs-template--28746912432356__slideshow_carousel_G7FaPK');
    if (!root) return;
    var track = root.querySelector('.cs__track');
    if (!track) return;
    var slides = [].slice.call(track.children);
    var dots = [].slice.call(root.querySelectorAll('.cs__dot'));
    var prevBtn = root.querySelector('.cs__arrow--prev');
    var nextBtn = root.querySelector('.cs__arrow--next');
    if (slides.length < 2) { track.style.cursor = 'default'; return; }

    var loop = root.getAttribute('data-loop') === 'true';
    var auto = root.getAttribute('data-autoplay') === 'true';
    var delay = parseInt(root.getAttribute('data-delay'), 10) || 5000;
    var hoverPause = root.getAttribute('data-hover') === 'true';
    var dragOn = root.getAttribute('data-drag') === 'true';
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    var pos = [], cur = 0, timer = 0, raf = 0, anim = 0;
    var paused = false, visible = true, drag = null, moved = false;

    function padLeft() { return parseFloat(getComputedStyle(track).paddingLeft) || 0; }

    function targetOf(slide) {
      var max = track.scrollWidth - track.clientWidth;
      return Math.min(Math.max(slide.offsetLeft - padLeft(), 0), max);
    }

    function nearest() {
      var l = track.scrollLeft, best = 0, d = Infinity;
      for (var i = 0; i < pos.length; i++) {
        var x = Math.abs(pos[i] - l);
        if (x < d) { d = x; best = i; }
      }
      return best;
    }

    function update() {
      cur = nearest();
      dots.forEach(function (d, i) {
        var on = i === cur;
        d.classList.toggle('is-active', on);
        if (on) d.setAttribute('aria-current', 'true'); else d.removeAttribute('aria-current');
      });
      if (!loop) {
        if (prevBtn) prevBtn.disabled = cur === 0;
        if (nextBtn) nextBtn.disabled = cur >= pos.length - 1;
      }
    }

    function measure() {
      pos = [];
      slides.forEach(function (s) {
        var t = targetOf(s);
        if (!pos.length || t - pos[pos.length - 1] > 2) pos.push(t);
      });
      dots.forEach(function (d, i) { d.hidden = i >= pos.length; });
      update();
    }

    function cancelAnim() {
      if (anim) { cancelAnimationFrame(anim); anim = 0; }
      track.classList.remove('is-anim');
    }

    function animateTo(x) {
      cancelAnim();
      var from = track.scrollLeft;
      var dist = x - from;
      if (Math.abs(dist) < 1) return;
      if (reduce) { track.scrollLeft = x; return; }
      var dur = 550, t0 = null;
      track.classList.add('is-anim');
      function step(ts) {
        if (t0 === null) t0 = ts;
        var p = Math.min((ts - t0) / dur, 1);
        var e = p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
        track.scrollLeft = from + dist * e;
        if (p < 1) {
          anim = requestAnimationFrame(step);
        } else {
          anim = 0;
          track.scrollLeft = x;
          track.classList.remove('is-anim');
        }
      }
      anim = requestAnimationFrame(step);
    }

    function go(i) {
      if (!pos.length) return;
      if (i < 0) i = loop ? pos.length - 1 : 0;
      if (i > pos.length - 1) i = loop ? 0 : pos.length - 1;
      animateTo(pos[i]);
    }

    function stop() { clearTimeout(timer); }

    function play() {
      stop();
      if (!auto || paused || !visible || document.hidden || pos.length < 2) return;
      timer = setTimeout(function () {
        if (!root.isConnected) return;
        var n = cur + 1;
        if (n > pos.length - 1) {
          if (!loop) return;
          n = 0;
        }
        go(n);
        play();
      }, delay);
    }

    track.addEventListener('scroll', function () {
      if (raf) return;
      raf = requestAnimationFrame(function () { raf = 0; update(); });
    }, { passive: true });

    if (prevBtn) prevBtn.addEventListener('click', function () { go(cur - 1); play(); });
    if (nextBtn) nextBtn.addEventListener('click', function () { go(cur + 1); play(); });
    dots.forEach(function (d) {
      d.addEventListener('click', function () { go(parseInt(d.getAttribute('data-index'), 10)); play(); });
    });

    if (dragOn) {
      track.addEventListener('pointerdown', function (e) {
        if (e.pointerType !== 'mouse' || e.button !== 0) return;
        cancelAnim();
        drag = { x: e.clientX, s: track.scrollLeft, m: false };
      });
      track.addEventListener('pointermove', function (e) {
        if (!drag) return;
        var dx = e.clientX - drag.x;
        if (!drag.m && Math.abs(dx) > 5) {
          drag.m = true;
          track.classList.add('is-drag');
        }
        if (drag.m) track.scrollLeft = drag.s - dx;
      });
      var endDrag = function () {
        if (!drag) return;
        var was = drag.m;
        drag = null;
        if (was) {
          moved = true;
          track.classList.remove('is-drag');
          go(nearest());
          setTimeout(function () { moved = false; }, 0);
          play();
        }
      };
      track.addEventListener('pointerup', endDrag);
      track.addEventListener('pointerleave', endDrag);
      track.addEventListener('pointercancel', endDrag);
      track.addEventListener('click', function (e) {
        if (moved) { e.preventDefault(); e.stopPropagation(); }
      }, true);
    }

    root.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { go(cur - 1); play(); }
      else if (e.key === 'ArrowRight') { go(cur + 1); play(); }
    });

    if (hoverPause) {
      root.addEventListener('pointerenter', function (e) {
        if (e.pointerType === 'mouse') { paused = true; stop(); }
      });
      root.addEventListener('pointerleave', function (e) {
        if (e.pointerType === 'mouse') { paused = false; play(); }
      });
    }

    function touchStart() { paused = true; stop(); cancelAnim(); }
    function touchEnd() { paused = false; play(); }
    track.addEventListener('touchstart', touchStart, { passive: true });
    track.addEventListener('touchend', touchEnd, { passive: true });
    track.addEventListener('touchcancel', touchEnd, { passive: true });

    root.addEventListener('focusin', function (e) {
      var kb = false;
      try { kb = e.target.matches(':focus-visible'); } catch (err) {}
      if (kb) { paused = true; stop(); }
    });
    root.addEventListener('focusout', function () { paused = false; play(); });

    document.addEventListener('visibilitychange', function () {
      if (!root.isConnected) return;
      if (document.hidden) stop(); else play();
    });

    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        visible = entries[0].isIntersecting;
        if (visible) play(); else stop();
      }, { threshold: 0.2 }).observe(root);
    }

    if ('ResizeObserver' in window) {
      new ResizeObserver(measure).observe(track);
    } else {
      window.addEventListener('resize', measure);
    }

    root.addEventListener('shopify:block:select', function (e) {
      var i = slides.indexOf(e.target);
      if (i < 0) return;
      paused = true;
      stop();
      cancelAnim();
      track.scrollLeft = targetOf(slides[i]);
    });
    root.addEventListener('shopify:block:deselect', function () { paused = false; play(); });

    measure();
    window.addEventListener('load', measure);
    play();
  })();
