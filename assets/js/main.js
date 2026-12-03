(function () {
  "use strict";
  var root = document.documentElement;

  // ---- light / dark theme toggle (initial value is set inline in <head> to avoid a flash)
  function currentTheme() {
    var t = root.getAttribute("data-theme");
    if (t) return t;
    return window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  document.querySelectorAll(".theme-toggle").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var next = currentTheme() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) {}
      var meta = document.querySelector('meta[name="theme-color"]');
      if (meta) meta.setAttribute("content", next === "dark" ? "#13120f" : "#c2410c");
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
  document.querySelectorAll(".thumb").forEach(function (t) {
    t.addEventListener("click", function () {
      if (!mainImg) return;
      mainImg.src = t.dataset.full;
      mainImg.alt = t.dataset.alt;
      document.querySelectorAll(".thumb").forEach(function (o) {
        o.classList.toggle("is-on", o === t);
        o.setAttribute("aria-pressed", String(o === t));
      });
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

    function apply() {
      var term = (q.value || "").trim().toLowerCase();
      var shown = 0;
      cards.forEach(function (c) {
        var ok = (active === "all" || c.dataset.cat === active) && (!term || c.dataset.search.indexOf(term) !== -1);
        c.hidden = !ok;
        if (ok) shown++;
      });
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
      apply();
    }
    buttons.forEach(function (b) { b.addEventListener("click", function () { setFilter(b.dataset.filter, true); }); });
    q.addEventListener("input", apply);
    window.addEventListener("hashchange", function () { setFilter(location.hash.slice(1), false); });
    setFilter(location.hash.slice(1) || "all", false);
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

  var y = document.querySelector("[data-year]");
  if (y) y.textContent = new Date().getFullYear();
})();
