// Modern futbolun dönemleri: aynı on bir oyuncu bir dizilişten diğerine yürür
(function () {
  const svg = document.getElementById('tarihSaha');
  if (!svg) return;
  const EN = document.documentElement.lang === 'en';
  const NS = 'http://www.w3.org/2000/svg';
  const V = JSON.parse(document.getElementById('tarihVeri').textContent);
  const metin = document.querySelectorAll('.tarih-metin li');
  const yillar = document.querySelectorAll('[data-yil]');
  const sonra = document.getElementById('tarihSonra');
  const az = matchMedia('(prefers-reduced-motion: reduce)');
  // Veride hücum yukarı, ekranda sağa
  const yer = function (p) { return [100 - p[1], p[0]]; };
  function ekle(ad, oz, ust) {
    const e = document.createElementNS(NS, ad);
    Object.keys(oz).forEach(function (k) { e.setAttribute(k, oz[k]); });
    (ust || svg).appendChild(e);
    return e;
  }
  const alt = ekle('g', { class: 'tarih-iz' });
  const oy = V[0].a.map(function () { return ekle('circle', { class: 'oy', r: 2.7 }); });
  const ust = ekle('g', {});
  const top = ekle('circle', { class: 'top', r: 1.5 });
  let simdi = 0, saat = [];
  function koy(e, p) { const q = yer(p); e.style.transform = 'translate(' + q[0] + 'px,' + q[1] + 'px)'; }
  function sonraKi(ms, is) { saat.push(setTimeout(is, az.matches ? 0 : ms)); }

  function git(i) {
    const d = V[i];
    saat.forEach(clearTimeout); saat = [];
    simdi = i;
    metin.forEach(function (m, k) { m.hidden = k !== i; });
    yillar.forEach(function (b, k) { b.setAttribute('aria-pressed', k === i); });
    const serit = yillar[i].parentNode;
    serit.scrollTo({ left: yillar[i].offsetLeft - serit.clientWidth / 2 + 30, behavior: az.matches ? 'auto' : 'smooth' });
    svg.setAttribute('aria-label', metin[i].dataset.alt);
    sonra.textContent = i === V.length - 1 ? (EN ? 'Back to the start' : 'Başa dön') : (EN ? 'Next era' : 'Sonraki dönem');
    alt.replaceChildren(); ust.replaceChildren();
    top.classList.remove('var');
    oy.forEach(function (o, k) {
      o.classList.toggle('yok', !d.a.length);
      o.classList.toggle('v', d.v.indexOf(k) > -1);
      if (d.a.length) koy(o, d.a[k]);
    });
    if (d.sut) sonraKi(300, function () {
      d.sut.forEach(function (s, k) {
        const q = yer(s), c = ekle('circle', { class: 'sut-iz', cx: q[0], cy: q[1], r: s[2] }, ust);
        c.style.animationDelay = k * 90 + 'ms';
      });
    });
    if (d.top) { koy(top, d.top[0]); sonraKi(900, function () { top.classList.add('var'); }); }
    sonraKi(1100, function () {
      d.b.forEach(function (p, k) {
        const a = yer(d.a[k]), b = yer(p), L = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (L < 1) return;
        if (!d.blok) {
          ekle('circle', { class: 'eski-yer', cx: a[0], cy: a[1], r: 2.4 }, alt);
          const u = Math.max(0, L - 3.4) / L;
          if (L > 7) ekle('line', { class: 'kosu', x1: a[0] + (b[0] - a[0]) * 3 / L, y1: a[1] + (b[1] - a[1]) * 3 / L, x2: a[0] + (b[0] - a[0]) * u, y2: a[1] + (b[1] - a[1]) * u }, alt);
        }
        koy(oy[k], p);
      });
      if (d.blok) { const b = d.blok; ekle('rect', { class: 'blok', x: 100 - b[1] - b[3], y: b[0], width: b[3], height: b[2] }, alt); }
      if (d.top) d.top.slice(1).forEach(function (p, k) {
        sonraKi(400 + k * 900, function () {
          const a = yer(d.top[k]), b = yer(p);
          ekle('line', { class: 'pas', x1: a[0], y1: a[1], x2: b[0], y2: b[1] }, alt);
          koy(top, p);
        });
      });
    });
  }
  yillar.forEach(function (b, i) {
    b.addEventListener('click', function () { git(i); });
    b.addEventListener('keydown', function (olay) {
      const h = { ArrowRight: i + 1, ArrowLeft: i - 1 }[olay.key];
      if (h === undefined || !yillar[h]) return;
      olay.preventDefault(); yillar[h].focus(); git(h);
    });
  });
  sonra.addEventListener('click', function () { git((simdi + 1) % V.length); });
  git(0);
}());
