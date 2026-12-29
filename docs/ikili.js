// Ana sayfadaki radar: üç hazır eşleşme arasında akar
(function () {
  const svg = document.getElementById('ikiliRadar');
  if (!svg) return;
  const V = JSON.parse(document.getElementById('ikiliVeri').textContent);
  const NS = 'http://www.w3.org/2000/svg';
  const az = matchMedia('(prefers-reduced-motion: reduce)');
  const n = V.olcut.length;
  const p = function (i, r) { const a = -Math.PI / 2 + i * 2 * Math.PI / n; return [Math.cos(a) * r, Math.sin(a) * r]; };
  const sekil = function (d) { return d.map(function (v, i) { return p(i, v * 0.44).map(function (x) { return x.toFixed(2); }).join(','); }).join(' '); };
  function ekle(ad, oz, m) { const e = document.createElementNS(NS, ad); Object.keys(oz).forEach(function (k) { e.setAttribute(k, oz[k]); }); if (m) e.textContent = m; svg.appendChild(e); return e; }
  [25, 50, 75, 100].forEach(function (h) { ekle('polygon', { class: 'halka', points: sekil(V.olcut.map(function () { return h; })) }); });
  V.olcut.forEach(function (ad, i) {
    const u = p(i, 44), y = p(i, 49);
    ekle('line', { class: 'halka', x1: 0, y1: 0, x2: u[0], y2: u[1] });
    ekle('text', { x: y[0], y: y[1] + 1.6, 'text-anchor': Math.abs(y[0]) < 4 ? 'middle' : y[0] > 0 ? 'start' : 'end' }, ad);
  });
  const alan = [ekle('polygon', { class: 'alan a' }), ekle('polygon', { class: 'alan b' })];
  let simdi = [V.olcut.map(function () { return 0; }), V.olcut.map(function () { return 0; })], kare = 0;
  function git(i) {
    const h = V.cift[i], bas = simdi, t0 = performance.now(), sure = az.matches ? 1 : 620;
    document.getElementById('ikiliA').textContent = h.a[0]; document.getElementById('ikiliB').textContent = h.b[0];
    document.getElementById('ikiliBag').search = '?' + new URLSearchParams({ a: h.a[0], b: h.b[0] });
    cancelAnimationFrame(kare);
    (function adim(t) {
      const u = Math.min(1, Math.max(0, (t - t0) / sure)), e = 1 - Math.pow(1 - u, 4);
      simdi = [h.a[1], h.b[1]].map(function (d, k) { return d.map(function (v, j) { return bas[k][j] + (v - bas[k][j]) * e; }); });
      simdi.forEach(function (d, k) { alan[k].setAttribute('points', sekil(d)); });
      if (u < 1) kare = requestAnimationFrame(adim);
    }(t0));
  }
  const dugme = document.querySelectorAll('[data-cift]');
  dugme.forEach(function (b, i) {
    b.addEventListener('click', function () { dugme.forEach(function (o) { o.setAttribute('aria-pressed', o === b); }); git(i); });
  });
  const g = new IntersectionObserver(function (o) { if (o[0].isIntersecting) { g.disconnect(); git(0); } }, { threshold: 0.3 });
  g.observe(svg);
}());
