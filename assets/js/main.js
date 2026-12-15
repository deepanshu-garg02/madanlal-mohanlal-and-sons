(function () {
  "use strict";
  var root = document.documentElement;

  // ---- light / dark theme toggle (initial value is set inline in <head> to avoid a flash)
  function currentTheme() {
    var t = root.getAttribute("data-theme");
    if (t) return t;
    return window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  var reduceMotion = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll(".theme-toggle").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var next = currentTheme() === "dark" ? "light" : "dark";
      function applyTheme() {
        root.setAttribute("data-theme", next);
        try { localStorage.setItem("theme", next); } catch (e) {}
        var meta = document.querySelector('meta[name="theme-color"]');
        if (meta) meta.setAttribute("content", next === "dark" ? "#13120f" : "#c2410c");
      }
      btn.classList.toggle("spin");
      if (!document.startViewTransition || reduceMotion) { applyTheme(); return; }
      // Circular reveal of the new theme, growing out of the toggle button.
      var r = btn.getBoundingClientRect();
      var x = r.left + r.width / 2, y = r.top + r.height / 2;
      var radius = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
      var t = document.startViewTransition(applyTheme);
      t.ready.then(function () {
        root.animate(
          { clipPath: ["circle(0px at " + x + "px " + y + "px)", "circle(" + radius + "px at " + x + "px " + y + "px)"] },
          { duration: 600, easing: "cubic-bezier(.2,.7,.2,1)", pseudoElement: "::view-transition-new(root)" }
        );
      }).catch(function () {});
    });
  });

  // ---- mobile menu
  var menuBtn = document.querySelector(".menu-toggle");
  var nav = document.getElementById("nav");
  if (menuBtn && nav) {
    menuBtn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", String(open));
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) { nav.classList.remove("open"); menuBtn.setAttribute("aria-expanded", "false"); }
    });
  }

  // ---- product gallery
  var mainImg = document.getElementById("main-img");
  var mainVideo = document.getElementById("main-video");
  var thumbs = document.querySelectorAll(".thumb");
  var swapTimer = null;
  function setActiveThumb(activeThumb) {
    thumbs.forEach(function (o) {
      var on = o === activeThumb;
      o.classList.toggle("is-on", on);
      o.setAttribute("aria-pressed", String(on));
    });
  }
  thumbs.forEach(function (t) {
    t.addEventListener("click", function () {
      if (t.dataset.video) {
        if (!mainVideo) return;
        clearTimeout(swapTimer);
        if (mainImg) {
          mainImg.classList.remove("swap");
          mainImg.hidden = true;
        }
        if (mainVideo.getAttribute("src") !== t.dataset.video) {
          mainVideo.src = t.dataset.video;
        }
        if (t.dataset.poster && mainVideo.getAttribute("poster") !== t.dataset.poster) {
          mainVideo.poster = t.dataset.poster;
        }
        mainVideo.setAttribute("aria-label", t.dataset.label || "Product video");
        mainVideo.preload = "metadata";
        mainVideo.hidden = false;
        setActiveThumb(t);
        if (!reduceMotion) {
          var playPromise = mainVideo.play();
          if (playPromise && typeof playPromise.catch === "function") playPromise.catch(function () {});
        }
        return;
      }
      if (!mainImg) return;
      var wasVideo = mainVideo && !mainVideo.hidden;
      if (mainVideo) {
        mainVideo.pause();
        mainVideo.hidden = true;
      }
      mainImg.hidden = false;
      setActiveThumb(t);
      if (!wasVideo && mainImg.getAttribute("src") === t.dataset.full) return;
      if (mainImg.getAttribute("src") === t.dataset.full) {
        mainImg.alt = t.dataset.alt;
        mainImg.classList.remove("swap");
        return;
      }
      var swapIn = function () { mainImg.classList.remove("swap"); };
      if (reduceMotion) {
        mainImg.src = t.dataset.full;
        mainImg.alt = t.dataset.alt;
      } else {
        clearTimeout(swapTimer);
        mainImg.classList.add("swap");
        swapTimer = setTimeout(function () {
          mainImg.addEventListener("load", swapIn, { once: true });
          mainImg.src = t.dataset.full;
          mainImg.alt = t.dataset.alt;
          if (mainImg.complete) swapIn();
        }, 180);
      }
    });
  });

  // ---- catalogue search + category filter
  var grid = document.getElementById("catalogue");
  if (grid) {
    var cards = Array.prototype.slice.call(grid.querySelectorAll(".card"));
    var q = document.getElementById("q");
    var empty = document.getElementById("empty");
    var buttons = document.querySelectorAll(".filter");
    var active = "all";
    var filterReady = false, popAll = false;

    function apply() {
      var term = (q.value || "").trim().toLowerCase();
      var shown = 0;
      cards.forEach(function (c) {
        var ok = (active === "all" || c.dataset.cat === active) && (!term || c.dataset.search.indexOf(term) !== -1);
        var was = c.hidden;
        c.hidden = !ok;
        if (ok) {
          if (filterReady && !reduceMotion && (was || popAll)) {
            c.classList.remove("pop"); void c.offsetWidth;
            c.style.setProperty("--pd", Math.min(shown, 12) * 35 + "ms");
            c.classList.add("pop");
          }
          shown++;
        }
      });
      popAll = false;
      empty.hidden = shown !== 0;
    }
    function setFilter(id, push) {
      var valid = Array.prototype.some.call(buttons, function (b) { return b.dataset.filter === id; });
      active = valid ? id : "all";
      buttons.forEach(function (b) {
        var on = b.dataset.filter === active;
        b.classList.toggle("is-on", on);
        b.setAttribute("aria-pressed", String(on));
      });
      if (push) history.replaceState(null, "", active === "all" ? location.pathname : "#" + active);
      popAll = true;
      apply();
    }
    var initialQ = "";
    try { initialQ = new URLSearchParams(location.search).get("q") || ""; } catch (e) {}
    if (initialQ) q.value = initialQ;
    buttons.forEach(function (b) { b.addEventListener("click", function () { setFilter(b.dataset.filter, true); }); });
    q.addEventListener("input", apply);
    window.addEventListener("hashchange", function () { setFilter(location.hash.slice(1), false); });
    setFilter(location.hash.slice(1) || "all", false);
    filterReady = true;
  }

  // ---- live Kota clock + open / closed status (shop time is IST, UTC+5:30). Mon–Sat 11:00–20:20.
  var badges = document.querySelectorAll("[data-open-status]");
  var clockTime = document.querySelector("[data-clock-time]");
  var clockDate = document.querySelector("[data-clock-date]");
  var DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function tick() {
    // Shift "now" into IST and read it with UTC getters, so the visitor's own time zone doesn't matter.
    var ist = new Date(Date.now() + 330 * 60000);
    var day = ist.getUTCDay(), h = ist.getUTCHours(), m = ist.getUTCMinutes(), sec = ist.getUTCSeconds();
    var mins = h * 60 + m;
    var open = day !== 0 && mins >= 660 && mins < 1220;
    if (clockTime) {
      clockTime.textContent = ((h % 12) || 12) + ":" + pad(m) + ":" + pad(sec) + (h < 12 ? " AM" : " PM");
      clockTime.setAttribute("datetime", ist.toISOString().slice(0, 19) + "+05:30");
    }
    if (clockDate) clockDate.textContent = DAYS[day] + ", " + ist.getUTCDate() + " " + MONTHS[ist.getUTCMonth()] + " " + ist.getUTCFullYear();
    badges.forEach(function (b) {
      b.textContent = open ? "Open now" : "Closed now";
      b.className = "open-badge " + (open ? "is-open" : "is-closed");
      b.hidden = false;
    });
    var rows = document.querySelectorAll(".hours tr");
    rows.forEach(function (r) { r.classList.toggle("today", r.getAttribute("data-day") === String((day + 6) % 7)); });
  }
  tick();
  setInterval(tick, 1000);

  // ================================================================ animations
  // Header shadow once the page is scrolled.
  var header = document.querySelector(".site-header");
  if (header) {
    var onScroll = function () { header.classList.toggle("scrolled", window.scrollY > 8); };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  // Images fade in when loaded; their frame shimmers until then.
  document.querySelectorAll(".card-media img, .mosaic img, .frame img, .thumb img").forEach(function (img) {
    var box = img.parentElement;
    var done = function () { img.classList.add("loaded"); box.classList.remove("loading"); };
    if (img.complete && img.naturalWidth) { done(); return; }
    box.classList.add("loading");
    img.addEventListener("load", done, { once: true });
    img.addEventListener("error", done, { once: true });
  });

  // Scroll reveal: tag elements, stagger siblings, reveal when they enter the viewport.
  var REVEAL = [
    [".section-head, .page-head h1, .page-head .lead, .toolbar", "up"],
    [".grid > .card, .cats > .cat, .buyers > .buyer, .steps > li, .stats-in > div, .faq-grid > .faq-item", "up"],
    [".howto, .panel, .pager, .detail-grid > *", "up"],
    [".about > div:first-child, .visit-info, .vcard > div", "left"],
    [".points > li, .map", "right"],
    [".chips > li", "zoom"],
    [".vcard-figure", "zoom"],
    [".p-info > *", "up"],
    [".gallery", "left"],
    [".footer-grid > div, .f-clock-row", "up"]
  ];
  if (!reduceMotion && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    REVEAL.forEach(function (pair) {
      document.querySelectorAll(pair[0]).forEach(function (el) {
        if (el.hasAttribute("data-reveal")) return;
        el.setAttribute("data-reveal", pair[1]);
        var sibs = Array.prototype.filter.call(el.parentElement.children, function (c) { return c.matches(pair[0]); });
        var i = sibs.indexOf(el);
        var step = pair[1] === "zoom" && el.matches(".chips > li") ? 25 : 70;
        el.style.setProperty("--d", (i % 8) * step + "ms");
        io.observe(el);
      });
    });
  }

  // Stats count up when they scroll into view (e.g. 1900 -> 1972, 0 -> 150+).
  var stats = document.querySelectorAll(".stats strong");
  if (stats.length && !reduceMotion && "IntersectionObserver" in window) {
    var countIO = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        countIO.unobserve(en.target);
        var el = en.target, m = el.textContent.trim().match(/^(\d+)(\+?)$/);
        if (!m) return;
        var end = +m[1], suffix = m[2], start = end > 1000 ? end - 73 : 0, t0 = null, dur = 1400;
        var step = function (ts) {
          if (t0 === null) t0 = ts;
          var p = Math.min(1, (ts - t0) / dur), e = 1 - Math.pow(1 - p, 3);
          el.textContent = Math.round(start + (end - start) * e) + suffix;
          if (p < 1) requestAnimationFrame(step); else el.classList.add("counted");
        };
        requestAnimationFrame(step);
      });
    }, { threshold: 0.6 });
    stats.forEach(function (s) { countIO.observe(s); });
  }

  // Visiting card tilts toward the pointer (mouse / trackpad only).
  var fig = document.querySelector(".vcard-figure");
  if (fig && !reduceMotion && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    fig.addEventListener("pointermove", function (ev) {
      var r = fig.getBoundingClientRect();
      var px = (ev.clientX - r.left) / r.width - 0.5, py = (ev.clientY - r.top) / r.height - 0.5;
      fig.classList.add("tilting");
      fig.style.setProperty("--ry", (px * 14).toFixed(2) + "deg");
      fig.style.setProperty("--rx", (-py * 12).toFixed(2) + "deg");
    });
    fig.addEventListener("pointerleave", function () {
      fig.classList.remove("tilting");
      fig.style.setProperty("--rx", "0deg");
      fig.style.setProperty("--ry", "0deg");
    });
  }

  window.__mmkReady = true;

  var y = document.querySelector("[data-year]");
  if (y) y.textContent = new Date().getFullYear();
})();
