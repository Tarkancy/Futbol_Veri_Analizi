// Gol tekrarı: pasların yeri ve zamanı StatsBomb kayıtlarından
(function () {
  const kutu = document.getElementById('golIzle');
  if (!kutu) return;
  const EN = document.documentElement.lang === 'en';
  const NS = 'http://www.w3.org/2000/svg';
  const GOLLER = JSON.parse(document.getElementById('golVeri').textContent);
  const svg = kutu.querySelector('svg');
  const liste = kutu.querySelector('.gol-pas');
  const oynat = document.getElementById('golOynat');
  const sahaDik = matchMedia('(max-width: 760px)');
  const azHareket = matchMedia('(prefers-reduced-motion: reduce)');
  const HIZ = 1.4, SUT = 0.55;
  let gol = GOLLER[0], t = 0, son = 0, calisiyor = false, dongu = 0, parca = null;

  const nokta = function (x, y) { return sahaDik.matches ? [y, 120 - x] : [x, y]; };
  function ekle(ad, oz, ust) {
    const e = document.createElementNS(NS, ad);
    Object.keys(oz).forEach(function (k) { e.setAttribute(k, oz[k]); });
    (ust || svg).appendChild(e);
    return e;
  }
  function kur() {
    svg.replaceChildren();
    const dik = sahaDik.matches;
    svg.setAttribute('viewBox', dik ? '-2 -5 84 127' : '-2 -4 127 88');
    const g = ekle('g', { class: 'cizgi', transform: dik ? 'translate(0 120) rotate(-90)' : '' });
    ekle('path', { d: 'M0 0H120V80H0ZM60 0V80M0 18H18V62H0M120 18H102V62H120M0 30H6V50H0M120 30H114V50H120M120 36H122.4V44H120' }, g);
    ekle('circle', { cx: 60, cy: 40, r: 10 }, g);
    ekle('path', { d: 'M18 32A10 10 0 0 1 18 48M102 32A10 10 0 0 0 102 48' }, g);
    const rakip = ekle('g', { class: 'rakipler' });
    gol.kare.forEach(function (o) {
      if (o[2]) return;
      const p = nokta(o[0], o[1]);
      ekle('circle', { cx: p[0], cy: p[1], r: 1.3, class: o[3] ? 'kaleci' : '' }, rakip);
    });
    parca = [];
    const hat = ekle('g', { class: 'hat' }), adlar = ekle('g', {});
    gol.pas.forEach(function (p, i) {
      const sira = gol.pas[i + 1];
      if (p[6] > p[3] && Math.hypot(p[4] - p[1], p[5] - p[2]) > 0.8) parca.push({ a: [p[1], p[2]], b: [p[4], p[5]], t0: p[3], t1: p[6], e: ekle('line', { class: 'surus' }, hat) });
      else parca.push({ a: [p[1], p[2]], b: [p[4], p[5]], t0: p[3], t1: p[6] });
      if (sira) parca.push({ a: [p[4], p[5]], b: [sira[1], sira[2]], t0: p[6], t1: sira[3], pas: true, e: ekle('line', { class: 'pas' }, hat) });
      else parca.push({ a: [p[4], p[5]], b: gol.son, t0: p[6], t1: p[6] + SUT, sut: true, e: ekle('line', { class: 'sut' }, hat) });
    });
    gol.pas.forEach(function (p, i) {
      const q = nokta(p[1], p[2]), g2 = ekle('g', { class: 'oy' + (i === gol.pas.length - 1 ? ' atan' : ''), 'data-t': p[3] }, adlar);
      ekle('circle', { cx: q[0], cy: q[1], r: i === gol.pas.length - 1 ? 1.9 : 1.5 }, g2);
      // Ad, oyuncunun topu götürdüğü yönün tersine yazılır
      const asagi = (dik && i === gol.pas.length - 1) || nokta(p[4], p[5])[1] < q[1] - 1 || (gol.pas[i - 1] && nokta(gol.pas[i - 1][4], gol.pas[i - 1][5])[1] < q[1] - 8);
      const genis = dik ? 80 : 120;
      const m = ekle('text', { x: Math.min(genis - 2, Math.max(2, q[0])), y: q[1] + (asagi ? (dik ? 5.4 : 5) : -2.8), 'text-anchor': q[0] < 10 ? 'start' : q[0] > genis - 10 ? 'end' : 'middle' }, g2);
      m.textContent = p[0];
    });
    svg.appendChild(rakip);
    parca.top = ekle('circle', { class: 'top', r: 1.25 });
    liste.replaceChildren();
    gol.pas.forEach(function (p, i) {
      const li = document.createElement('li'), b = document.createElement('button');
      b.type = 'button';
      const ad = document.createElement('span'), sn = document.createElement('span');
      ad.textContent = p[0];
      sn.textContent = i === gol.pas.length - 1 ? (EN ? 'goal' : 'gol') : p[3].toLocaleString(EN ? 'en-GB' : 'tr-TR', { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + (EN ? ' s' : ' sn');
      b.append(ad, sn);
      b.addEventListener('click', function () { dur(); t = i === gol.pas.length - 1 ? bitis() : p[3]; goster(); });
      li.appendChild(b); liste.appendChild(li);
    });
    document.getElementById('golMac').textContent = gol.mac;
    document.getElementById('golDk').textContent = EN ? gol.tur + ', minute ' + gol.dk : gol.tur + ', ' + gol.dk + '. dakika';
  }
  function bitis() { return gol.sure + SUT; }
  function goster() {
    let yer = parca[0].a;
    parca.forEach(function (p) {
      const u = p.t1 > p.t0 ? Math.min(1, Math.max(0, (t - p.t0) / (p.t1 - p.t0))) : t >= p.t0 ? 1 : 0;
      // Pas hızlı çıkar, sonra yavaşlar
      const e = p.pas ? 1 - Math.pow(1 - u, 1.6) : u;
      const s = [p.a[0] + (p.b[0] - p.a[0]) * e, p.a[1] + (p.b[1] - p.a[1]) * e];
      if (t >= p.t0) yer = s;
      if (!p.e) return;
      const a = nokta(p.a[0], p.a[1]), b = nokta(s[0], s[1]);
      p.e.setAttribute('x1', a[0]); p.e.setAttribute('y1', a[1]); p.e.setAttribute('x2', b[0]); p.e.setAttribute('y2', b[1]);
      p.e.style.visibility = u > 0 ? 'visible' : 'hidden';
    });
    const y = nokta(yer[0], yer[1]);
    parca.top.setAttribute('cx', y[0]); parca.top.setAttribute('cy', y[1]);
    let etkin = 0;
    gol.pas.forEach(function (p, i) { if (t >= p[3] - 0.001) etkin = i; });
    svg.querySelectorAll('.oy').forEach(function (o, i) { o.classList.toggle('acik', t >= gol.pas[i][3] - 0.25); });
    liste.querySelectorAll('button').forEach(function (b, i) { if (i === etkin) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current'); });
    const bitti = t >= bitis();
    svg.classList.toggle('vurus', t >= gol.sure);
    const oran = Math.round(gol.xg * 100);
    document.getElementById('golSonuc').textContent = bitti
      ? (EN ? 'The model gave ' + gol.atan + '’s shot a ' + oran + '% chance' : 'Model bu şuta %' + oran + ' gol olasılığı verdi')
      : (EN ? 'Second ' : 'Saniye ') + Math.floor(t);
    oynat.textContent = calisiyor ? (EN ? 'Pause' : 'Duraklat') : bitti ? (EN ? 'Play again' : 'Yeniden oynat') : (EN ? 'Play' : 'Oynat');
  }
  function kare(an) {
    if (!calisiyor) return;
    t = Math.min(bitis(), t + Math.min(0.1, (an - son) / 1000) * HIZ); son = an;
    if (t >= bitis()) calisiyor = false;
    goster();
    if (calisiyor) dongu = requestAnimationFrame(kare);
  }
  function basla() { if (t >= bitis()) t = 0; calisiyor = true; son = performance.now(); goster(); dongu = requestAnimationFrame(kare); }
  function dur() { calisiyor = false; cancelAnimationFrame(dongu); }
  oynat.addEventListener('click', function () { if (calisiyor) { dur(); goster(); } else basla(); });
  kutu.querySelectorAll('[data-gol]').forEach(function (b, i, hepsi) {
    b.addEventListener('click', function () {
      hepsi.forEach(function (o) { o.setAttribute('aria-pressed', o === b); });
      dur(); gol = GOLLER[i]; kur();
      if (azHareket.matches) { t = bitis(); goster(); } else { t = 0; basla(); }
    });
  });
  sahaDik.addEventListener('change', function () { kur(); goster(); });
  kur(); t = bitis(); goster();
  let basladi = false, durdurdu = false;
  new IntersectionObserver(function (g) {
    const v = g[0].isIntersecting;
    if (v && !basladi && !azHareket.matches) { basladi = true; t = 0; basla(); } else if (!v && calisiyor) { dur(); durdurdu = true; goster(); } else if (v && durdurdu) { durdurdu = false; basla(); }
  }, { threshold: 0.45 }).observe(svg);
}());
