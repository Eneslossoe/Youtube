// Animasyon yardımcıları (kare kare deterministik render için)
(function () {
  const Q = new URLSearchParams(location.search);
  window.GS = Q.get('gs') === '1';            // yeşil ekran modu
  window.Q = Q;
  if (GS) document.documentElement.classList.add('gs');
  window.clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  window.seg = (t, a, b) => clamp((t - a) / (b - a));
  window.lerp = (a, b, p) => a + (b - a) * p;
  window.E = {
    inOut: p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2,
    out: p => 1 - Math.pow(1 - p, 3),
    in: p => p * p * p,
    outQuint: p => 1 - Math.pow(1 - p, 5),
    outBack: (p, s = 1.70158) => { const c3 = s + 1; return 1 + c3 * Math.pow(p - 1, 3) + s * Math.pow(p - 1, 2); },
    inBack: (p, s = 1.70158) => (s + 1) * p * p * p - s * p * p,
    outElastic: p => p === 0 ? 0 : p === 1 ? 1 : Math.pow(2, -10 * p) * Math.sin((p * 10 - .75) * (2 * Math.PI / 3)) + 1,
  };
  // İkinci dereceden bezier noktası
  window.bez = (a, c, b, p) => ({
    x: (1 - p) * (1 - p) * a.x + 2 * (1 - p) * p * c.x + p * p * b.x,
    y: (1 - p) * (1 - p) * a.y + 2 * (1 - p) * p * c.y + p * p * b.y,
  });
  window.center = (el) => { const r = el.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; };
})();
