/* The hero sea — a slow horizon, not a game engine. It is scenery behind the
   title: no pointer capture, no work when off-screen, one still frame for
   readers who ask for reduced motion. */
(function () {
  "use strict";
  var canvas = document.getElementById("sea");
  if (!canvas || !canvas.getContext) return;
  var ctx = canvas.getContext("2d");
  var host = canvas.parentElement;
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)");
  var dpr = 1, w = 0, h = 0, raf = 0, last = 0, t = 0, visible = true;

  function resize() {
    var r = host.getBoundingClientRect();
    w = Math.max(320, Math.round(r.width));
    h = Math.max(420, Math.round(r.height));
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    canvas.style.width = w + "px";
    canvas.style.height = h + "px";
    draw(t);
  }

  function wave(yBase, amp, length, speed, phase, alpha, bottom) {
    ctx.beginPath();
    ctx.moveTo(0, h + 2);
    for (var x = 0; x <= w + 12; x += 10) {
      var y = yBase
        + Math.sin(x / length + t * speed + phase) * amp
        + Math.sin(x / (length * 0.47) - t * speed * 0.6 + phase * 2.1) * amp * 0.32;
      ctx.lineTo(x, y);
    }
    ctx.lineTo(w + 12, h + 2);
    ctx.closePath();
    var g = ctx.createLinearGradient(0, yBase - amp, 0, h);
    g.addColorStop(0, "rgba(13, 54, 68, " + alpha + ")");
    g.addColorStop(1, bottom || "rgba(4, 16, 24, 0.92)");
    ctx.fillStyle = g;
    ctx.fill();
  }

  function draw(time) {
    t = time / 1000;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);

    var sky = ctx.createLinearGradient(0, 0, 0, h);
    sky.addColorStop(0, "#04131c");
    sky.addColorStop(0.42, "#0a222d");
    sky.addColorStop(0.52, "#0c2f3a");
    sky.addColorStop(1, "#04131c");
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, w, h);

    var horizon = h * 0.47;
    var sunX = w * 0.72, sunY = horizon - h * 0.065;

    // a low sun and its spill across the water
    var glow = ctx.createRadialGradient(sunX, sunY, 2, sunX, sunY, Math.max(w, h) * 0.48);
    glow.addColorStop(0, "rgba(246, 215, 154, 0.62)");
    glow.addColorStop(0.12, "rgba(230, 180, 94, 0.24)");
    glow.addColorStop(0.46, "rgba(207, 100, 73, 0.07)");
    glow.addColorStop(1, "rgba(4, 19, 28, 0)");
    ctx.fillStyle = glow;
    ctx.fillRect(0, 0, w, h);

    // a thin mast-and-sail silhouette, far off, to give the horizon a scale
    var sx = w * 0.22, sy = horizon - 1;
    ctx.save();
    ctx.translate(sx, sy);
    ctx.fillStyle = "rgba(3, 13, 20, 0.82)";
    ctx.beginPath();
    ctx.moveTo(0, 0); ctx.lineTo(0, -26); ctx.lineTo(1.4, -26); ctx.lineTo(1.4, 0); ctx.closePath(); ctx.fill();
    ctx.beginPath();
    ctx.moveTo(2, -25); ctx.lineTo(16, -12); ctx.lineTo(2, -12); ctx.closePath(); ctx.fill();
    ctx.beginPath();
    ctx.moveTo(-2, -20); ctx.lineTo(-12, -11); ctx.lineTo(-2, -11); ctx.closePath(); ctx.fill();
    ctx.restore();

    // layered swell
    var sea = h - horizon;
    wave(horizon + sea * 0.12, sea * 0.016, 150, 0.35, 0.2, 0.38, "rgba(5, 18, 26, 0.09)");
    wave(horizon + sea * 0.24, sea * 0.023, 125, 0.29, 1.8, 0.42, "rgba(4, 16, 24, 0.22)");
    wave(horizon + sea * 0.40, sea * 0.031, 160, 0.25, 0.6, 0.48, "rgba(4, 15, 22, 0.48)");
    wave(horizon + sea * 0.59, sea * 0.038, 185, 0.21, 2.5, 0.6, "rgba(4, 14, 21, 0.72)");
    wave(horizon + sea * 0.78, sea * 0.046, 215, 0.17, 4.2, 0.74, "rgba(4, 13, 20, 0.88)");
    wave(horizon + sea * 0.98, sea * 0.05, 250, 0.13, 1.1, 0.86, "rgba(3, 11, 17, 0.96)");

    // glints of the low sun on the water
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    for (var i = 0; i < 14; i++) {
      var gy = horizon + 8 + i * (sea / 16);
      var gw = (4 + i * 3.2) * (0.7 + 0.3 * Math.sin(t * 0.5 + i * 1.7));
      var gx = sunX + Math.sin(t * 0.35 + i * 2.3) * (4 + i * 1.2);
      ctx.fillStyle = "rgba(246, 215, 154, " + (0.2 - i * 0.011) + ")";
      ctx.fillRect(gx - gw / 2, gy, gw, 1);
    }
    ctx.restore();

    // a few faint stars, only in the upper sky
    for (var s = 0; s < 26; s++) {
      var sxp = ((s * 197.3 + 53) % 1000) / 1000 * w;
      var syp = ((s * 83.7 + 17) % 1000) / 1000 * horizon * 0.72;
      var a = 0.10 + 0.10 * Math.sin(t * 0.35 + s);
      ctx.fillStyle = "rgba(245, 237, 220, " + a + ")";
      ctx.fillRect(sxp, syp, 1, 1);
    }
  }

  function tick(now) {
    if (!visible) { raf = 0; return; }
    if (now - last > 70) { draw(now); last = now; }
    raf = requestAnimationFrame(tick);
  }
  function start() {
    if (raf || reduce.matches || !visible) return;
    last = 0; raf = requestAnimationFrame(tick);
  }
  function stop() { if (raf) { cancelAnimationFrame(raf); raf = 0; } }

  resize();
  window.addEventListener("resize", resize, { passive: true });
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[0].isIntersecting;
      if (visible) start(); else stop();
    }, { threshold: 0.01 }).observe(host);
  }
  if (reduce.addEventListener) reduce.addEventListener("change", function () { if (reduce.matches) { stop(); draw(0); } else start(); });
  if (reduce.matches) draw(0); else start();
})();
