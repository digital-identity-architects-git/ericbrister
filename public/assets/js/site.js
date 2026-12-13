/* Eric Brister — site behaviour: particle network, header, menu, reveal. */
(function () {
  "use strict";

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- Header state ---------- */
  var header = document.querySelector("[data-header]");
  function onScroll() {
    if (header) header.classList.toggle("is-scrolled", window.scrollY > 12);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- Mobile menu ---------- */
  var toggle = document.querySelector("[data-nav-toggle]");
  if (toggle) {
    var setOpen = function (open) {
      document.body.classList.toggle("nav-open", open);
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    };
    toggle.addEventListener("click", function () {
      setOpen(!document.body.classList.contains("nav-open"));
    });
    document.querySelectorAll(".nav a").forEach(function (a) {
      a.addEventListener("click", function () { setOpen(false); });
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") setOpen(false);
    });
  }

  /* ---------- Reveal on scroll ---------- */
  var reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && !reduceMotion) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add("is-in"); });
  }

  /* ---------- Particle network ---------- */
  var canvas = document.querySelector("[data-net]");
  if (!canvas || !canvas.getContext) return;
  var ctx = canvas.getContext("2d");
  var host = canvas.parentElement;
  var dpr = 1, W = 0, H = 0, nodes = [], linkDist = 150;
  var mouse = { x: -9999, y: -9999, active: false };
  var running = false, visible = true, raf = 0;

  function size() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = host.clientWidth; H = host.clientHeight;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    linkDist = W < 640 ? 110 : 150;
    var target = Math.round(Math.min(130, Math.max(36, (W * H) / 11000)));
    while (nodes.length < target) nodes.push(makeNode());
    nodes.length = target;
    nodes.forEach(function (n) { n.x = Math.min(n.x, W); n.y = Math.min(n.y, H); });
  }

  function makeNode() {
    var speed = 0.12 + Math.random() * 0.28, a = Math.random() * Math.PI * 2;
    return {
      x: Math.random() * (W || 1200), y: Math.random() * (H || 800),
      vx: Math.cos(a) * speed, vy: Math.sin(a) * speed,
      r: 0.8 + Math.random() * 1.8,
      hub: Math.random() < 0.08,
      phase: Math.random() * Math.PI * 2
    };
  }

  function step(t) {
    ctx.clearRect(0, 0, W, H);
    var i, j, a, b, dx, dy, d2, d, o, max2 = linkDist * linkDist;

    for (i = 0; i < nodes.length; i++) {
      a = nodes[i];
      a.x += a.vx; a.y += a.vy;
      if (a.x < -20) a.x = W + 20; else if (a.x > W + 20) a.x = -20;
      if (a.y < -20) a.y = H + 20; else if (a.y > H + 20) a.y = -20;
      if (mouse.active) {
        dx = mouse.x - a.x; dy = mouse.y - a.y; d2 = dx * dx + dy * dy;
        if (d2 < 40000 && d2 > 1) { d = Math.sqrt(d2); a.x += (dx / d) * 0.35; a.y += (dy / d) * 0.35; }
      }
    }

    ctx.lineWidth = 1;
    for (i = 0; i < nodes.length; i++) {
      a = nodes[i];
      for (j = i + 1; j < nodes.length; j++) {
        b = nodes[j];
        dx = a.x - b.x; dy = a.y - b.y; d2 = dx * dx + dy * dy;
        if (d2 < max2) {
          o = 1 - Math.sqrt(d2) / linkDist;
          ctx.strokeStyle = "rgba(110,170,255," + (o * 0.32).toFixed(3) + ")";
          ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
        }
      }
      if (mouse.active) {
        dx = a.x - mouse.x; dy = a.y - mouse.y; d2 = dx * dx + dy * dy;
        if (d2 < 32400) {
          o = 1 - Math.sqrt(d2) / 180;
          ctx.strokeStyle = "rgba(127,227,255," + (o * 0.55).toFixed(3) + ")";
          ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(mouse.x, mouse.y); ctx.stroke();
        }
      }
    }

    for (i = 0; i < nodes.length; i++) {
      a = nodes[i];
      var tw = 0.65 + 0.35 * Math.sin((t || 0) / 900 + a.phase);
      if (a.hub) {
        ctx.fillStyle = "rgba(127,227,255," + (0.12 * tw).toFixed(3) + ")";
        ctx.beginPath(); ctx.arc(a.x, a.y, a.r * 5, 0, Math.PI * 2); ctx.fill();
      }
      ctx.fillStyle = a.hub ? "rgba(160,235,255," + (0.95 * tw).toFixed(3) + ")" : "rgba(150,190,255," + (0.7 * tw).toFixed(3) + ")";
      ctx.beginPath(); ctx.arc(a.x, a.y, a.hub ? a.r + 1 : a.r, 0, Math.PI * 2); ctx.fill();
    }
  }

  function loop(t) {
    if (!running) return;
    step(t);
    raf = requestAnimationFrame(loop);
  }
  function start() {
    if (running || reduceMotion || !visible || document.hidden) return;
    running = true; raf = requestAnimationFrame(loop);
  }
  function stop() { running = false; cancelAnimationFrame(raf); }

  size();
  step(0);
  start();

  var resizeTimer;
  window.addEventListener("resize", function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function () { size(); if (!running) step(0); }, 120);
  });
  host.addEventListener("pointermove", function (e) {
    var r = canvas.getBoundingClientRect();
    mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top; mouse.active = e.pointerType === "mouse";
  });
  host.addEventListener("pointerleave", function () { mouse.active = false; });
  document.addEventListener("visibilitychange", function () { document.hidden ? stop() : start(); });
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[0].isIntersecting;
      visible ? start() : stop();
    }).observe(host);
  }
})();
