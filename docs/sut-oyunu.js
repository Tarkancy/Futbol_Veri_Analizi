// Şut oyunu: ziyaretçi sahada bir nokta seçer, gol olasılığı uygulamanın xG modelinden gelir (xg-model.js)
(function () {
  const tuval = document.getElementById('sutTuval');
  if (!tuval) return;
  const EN = document.documentElement.lang === 'en';
  const c = tuval.getContext('2d');
  const $ = function (id) { return document.getElementById(id); };
  const sonuc = $('sutSonuc');
  const azHareket = matchMedia('(prefers-reduced-motion: reduce)');
  const RENK = { zemin: '#162447', serit: '#1B2C55', cizgi: '#C6D0E8', file: 'rgba(198,208,232,.35)', tribun: '#0E1833', rakip: '#86A3E0', kaleci: '#EE8A3C', biz: '#FBF8F3', top: '#FFFFFF' };
  // Penaltı dışındaki 5.777 golsüz şutun sonucu: önünde savunmacı yokken blok sayılmaz
  const KURTARIS = 0.25, BLOK = 0.31, DIS = 0.44;

  let en = 0, boy = 0, kamera = null;
  let top = { x: 47, d: 17 };
  let imlec = null;
  let durumu = 'bekle';
  let sut = null;
  let yagmur = null;
  let kutlama = -1e9;
  let gorunur = false, dongu = 0;
  const skor = { sut: 0, gol: 0, xg: 0 };
  const seyirci = [];
  for (let r = 0; r < 9; r++) {
    for (let x = -46 + (r % 2) * 0.7; x < 126; x += 1.5) {
      seyirci.push({ x: x, d: -11 - r * 1.7, h: 1.4 + r * 1.25, faz: Math.random() * 6.3, ton: Math.random() });
    }
  }

  // Kamera: topun arkasında ve yukarıda. x sahanın eni (0-80), d kale çizgisine uzaklık, h yükseklik
  function ham(x, d, h) {
    const k = kamera;
    const ox = x - 40, oy = k.d - d, oz = h - k.h;
    const ileri = oy * k.cos - oz * k.sin;
    const yukari = oy * k.sin + oz * k.cos;
    return [ox / ileri, -yukari / ileri, ileri];
  }
  function iz(x, d, h) {
    const p = ham(x, d, h || 0);
    return [p[0] * kamera.f + kamera.tx, p[1] * kamera.f + kamera.ty, kamera.f / p[2]];
  }
  function tersIz(px, py) {
    const u = (px - kamera.tx) / kamera.f, v = -(py - kamera.ty) / kamera.f;
    const egim = kamera.sin - v * kamera.cos; // yere inen ışın
    if (egim <= 0.02) return null;
    const ileri = kamera.h / egim;
    return { x: 40 + u * ileri, d: kamera.d - ileri * (kamera.cos + v * kamera.sin) };
  }
  function boyutla() {
    const k = tuval.getBoundingClientRect();
    if (!k.width) return;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    en = k.width; boy = k.height;
    tuval.width = Math.round(en * dpr); tuval.height = Math.round(boy * dpr);
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    const dik = en / boy < 1.1;
    const h = dik ? 19 : 12.5, d = dik ? 47 : 43, bak = dik ? 6 : 3;
    const a = Math.atan2(h, d - bak);
    kamera = { d: d, h: h, cos: Math.cos(a), sin: Math.sin(a), f: 1, tx: 0, ty: 0 };
    const uclar = (dik ? [[24, 18, 0], [56, 18, 0], [40, 29, 0], [40, -21, 10]] : [[14, 18, 0], [66, 18, 0], [40, 27.5, 0], [40, -18, 8]]).map(function (p) { return ham(p[0], p[1], p[2]); });
    const xs = uclar.map(function (p) { return p[0]; }), ys = uclar.map(function (p) { return p[1]; });
    const gen = Math.max.apply(0, xs) - Math.min.apply(0, xs), yuk = Math.max.apply(0, ys) - Math.min.apply(0, ys);
    kamera.f = Math.max(en / gen, boy / yuk);
    kamera.tx = en / 2;
    kamera.ty = boy - Math.max.apply(0, ys) * kamera.f;
    ciz(performance.now());
  }

  function yol(noktalar) {
    c.beginPath();
    noktalar.forEach(function (p, i) { const q = iz(p[0], p[1], p[2]); if (i) c.lineTo(q[0], q[1]); else c.moveTo(q[0], q[1]); });
  }
  function yay(mx, md, r, a0, a1) {
    const n = [];
    for (let i = 0; i <= 28; i++) { const a = a0 + (a1 - a0) * i / 28; n.push([mx + Math.cos(a) * r, md + Math.sin(a) * r, 0]); }
    return n;
  }
  function cizgi(n) { yol(n); c.stroke(); }

  function saha(t) {
    c.fillStyle = RENK.tribun; c.fillRect(0, 0, en, boy);
    const gecen = (t - kutlama) / 1000;
    const cos = gecen < 2.6 ? Math.min(1, (2.6 - gecen)) : 0;
    seyirci.forEach(function (s) {
      const z = cos ? Math.abs(Math.sin(gecen * 7 + s.faz)) * 1.1 * cos : 0;
      const p = iz(s.x, s.d, s.h + z);
      if (p[0] < -4 || p[0] > en + 4 || p[1] < -4) return;
      c.fillStyle = cos && s.ton > 0.62 ? RENK.kaleci : s.ton > 0.75 ? '#6B7CA6' : s.ton > 0.4 ? '#3E5080' : '#2A3A66';
      c.beginPath(); c.arc(p[0], p[1], Math.max(1, p[2] * 0.42), 0, 6.3); c.fill();
    });
    yol([[-60, -8, 0], [140, -8, 0], [140, 60, 0], [-60, 60, 0]].map(function (p) { return [p[0], Math.min(p[1], kamera.d - 8), 0]; }));
    c.fillStyle = RENK.zemin; c.fill();
    for (let d = 0; d < 36; d += 12) { const s = Math.min(d + 6, kamera.d - 8); yol([[-60, d, 0], [140, d, 0], [140, s, 0], [-60, s, 0]]); c.fillStyle = RENK.serit; c.fill(); }
    yol([[-60, -8, 0], [140, -8, 0], [140, -8, 1.1], [-60, -8, 1.1]]); c.fillStyle = '#22356A'; c.fill();
    c.strokeStyle = RENK.cizgi; c.lineWidth = Math.max(1.2, en / 700); c.lineJoin = 'round';
    cizgi([[0, 32], [0, 0], [80, 0], [80, 32]]);
    cizgi([[18, 0], [18, 18], [62, 18], [62, 0]]);
    cizgi([[30, 0], [30, 6], [50, 6], [50, 0]]);
    const a = Math.asin(6 / 10);
    cizgi(yay(40, 12, 10, a, Math.PI - a));
    const p = iz(40, 12, 0); c.fillStyle = RENK.cizgi; c.beginPath(); c.ellipse(p[0], p[1], p[2] * 0.25, p[2] * 0.12, 0, 0, 6.3); c.fill();
  }

  function kale(t) {
    const g = (t - kutlama) / 1000;
    const sis = g < 0.9 && sut ? Math.sin(g * 18) * Math.exp(-g * 5) * 0.9 + Math.exp(-g * 6) * 0.9 : 0;
    const bx = sut ? sut.hx : 40, bh = sut ? sut.hh : 1;
    const arka = function (x, h) {
      const u = Math.exp(-((x - bx) * (x - bx) + (h - bh) * (h - bh)) / 1.6);
      return -2.4 + h * 0.45 - sis * u;
    };
    c.strokeStyle = RENK.file; c.lineWidth = 1;
    for (let i = 0; i <= 12; i++) { const x = 36 + i * 8 / 12, n = []; for (let j = 0; j <= 6; j++) { const h = j * 2.67 / 6; n.push([x, arka(x, h), h]); } n.push([x, 0, 2.67]); cizgi(n); }
    for (let j = 0; j <= 6; j++) { const h = j * 2.67 / 6, n = [[36, 0, h]]; for (let i = 0; i <= 12; i++) { const x = 36 + i * 8 / 12; n.push([x, arka(x, h), h]); } n.push([44, 0, h]); cizgi(n); }
    c.strokeStyle = '#FFFFFF'; c.lineWidth = Math.max(2.5, iz(40, 0, 0)[2] * 0.17); c.lineCap = 'round';
    cizgi([[36, 0, 0], [36, 0, 2.67], [44, 0, 2.67], [44, 0, 0]]);
    c.lineCap = 'butt';
  }

  function adam(x, d, renk, egim, zipla) {
    const p = iz(x, d, 0), s = p[2];
    c.fillStyle = 'rgba(0,0,0,.28)'; c.beginPath(); c.ellipse(p[0], p[1], s * 0.75, s * 0.26, 0, 0, 6.3); c.fill();
    c.save(); c.translate(p[0], p[1] - (zipla || 0) * s); c.rotate(egim || 0);
    c.fillStyle = renk;
    c.beginPath(); c.roundRect(-s * 0.4, -s * 1.5, s * 0.8, s * 0.95, s * 0.3); c.fill();
    c.beginPath(); c.roundRect(-s * 0.33, -s * 0.8, s * 0.28, s * 0.8, s * 0.1); c.roundRect(s * 0.05, -s * 0.8, s * 0.28, s * 0.8, s * 0.1); c.fill();
    c.beginPath(); c.arc(0, -s * 1.86, s * 0.3, 0, 6.3); c.fill();
    c.restore();
  }
  function topCiz(x, d, h, saydam) {
    const y = iz(x, d, 0), p = iz(x, d, h + 0.2);
    c.globalAlpha = saydam || 1;
    c.fillStyle = 'rgba(0,0,0,.35)'; c.beginPath(); c.ellipse(y[0], y[1], y[2] * 0.34, y[2] * 0.13, 0, 0, 6.3); c.fill();
    c.fillStyle = RENK.top; c.beginPath(); c.arc(p[0], p[1], Math.max(3, p[2] * 0.3), 0, 6.3); c.fill();
    c.globalAlpha = 1;
  }

  // Savunmacılar topla kale arasındaki hatta durur
  function savunma() {
    const n = [];
    const dx = 40 - top.x, L = Math.hypot(dx, top.d);
    const nx = top.d / L, nd = dx / L;
    [[0.3, 0.8], [0.52, -1.3], [0.42, -0.3]].slice(0, durum.savunmaci).forEach(function (s) {
      n.push([top.x + dx * s[0] + nx * s[1], top.d * (1 - s[0]) + nd * s[1]]);
    });
    return n;
  }
  function kaleciYeri() {
    const L = Math.hypot(40 - top.x, top.d), a = Math.min(3.2, L / 2) / L;
    return [40 - (40 - top.x) * a, top.d * a];
  }

  function yeniSut(zar) {
    const xg = xgHesapla(120 - top.d, top.x).xg;
    const L = Math.hypot(40 - top.x, top.d);
    const s = { xg: xg, x: top.x, d: top.d, sure: 330 + L * 17, yay: 0.25 + L * 0.035 };
    const yon = Math.random() < 0.5 ? -1 : 1;
    if (zar < xg) {
      s.tur = 'gol'; s.hx = 40 + yon * (1.9 + Math.random() * 1.7); s.hh = 0.2 + Math.random() * 2; s.hd = -1.3;
    } else {
      const blokVar = durum.savunmaci > 0;
      const z = Math.random() * (KURTARIS + DIS + (blokVar ? BLOK : 0));
      if (z < KURTARIS) { s.tur = 'kurtaris'; s.hx = 40 + yon * Math.random() * 2.6; s.hh = 0.4 + Math.random() * 1.4; s.hd = 0.9; }
      else if (z < KURTARIS + DIS) {
        s.tur = 'dis'; s.hd = -6;
        if (Math.random() < 0.45) { s.hx = 40 + (Math.random() - 0.5) * 9; s.hh = 4.2 + Math.random() * 2.5; }
        else { s.hx = 40 + yon * (5.4 + Math.random() * 4); s.hh = 0.3 + Math.random() * 2.6; }
      } else {
        const a = savunma()[0]; s.tur = 'blok'; s.hx = a[0]; s.hd = a[1]; s.hh = 0.7; s.sure *= 0.35; s.yay = 0.1;
      }
    }
    s.kx = s.tur === 'kurtaris' ? s.hx : 40 + (Math.random() < 0.6 ? Math.sign(s.hx - 40) : -Math.sign(s.hx - 40)) * 2.1;
    return s;
  }
  function yer(s, u) {
    const e = u;
    return [s.x + (s.hx - s.x) * e + Math.sin(Math.PI * e) * (s.hx > 40 ? 0.7 : -0.7), s.d + (s.hd - s.d) * e, s.hh * e * e + s.yay * 4 * e * (1 - e)];
  }
  function sekme(s, ms) { // kurtarılan, bloklanan ya da ağlara giden topun devamı
    const u = Math.min(1, ms / 700), dus = Math.max(0, s.hh * (1 - u * u));
    if (s.tur === 'gol') return [s.hx, s.hd, Math.max(0, s.hh - ms * ms / 90000)];
    if (s.tur === 'dis') return [s.hx + (s.hx - s.x) * 0.1 * u, s.hd - 3 * u, dus];
    return [s.hx + (s.hx >= 40 ? 5 : -5) * u, s.hd + 4 * u, dus + Math.sin(Math.PI * u) * 0.8];
  }

  function ciz(t) {
    if (!kamera) return;
    saha(t);
    const varlik = [];
    const kale0 = kaleciYeri();
    let kx = kale0[0], egim = 0, zipla = 0, topla = null;
    if (sut) {
      const ms = t - sut.t0;
      const vurus = 320;
      if (ms < vurus) {
        const u = ms / vurus;
        varlik.push([top.d + 3.4 * (1 - u) + 0.7, function () { adam(top.x - 1.7 + 0.9 * u, top.d + 3.4 * (1 - u) + 0.7, RENK.biz, 0.08); }]);
        topla = [top.x, top.d, 0];
      } else {
        const u = Math.min(1, (ms - vurus) / sut.sure);
        topla = u < 1 ? yer(sut, u) : sekme(sut, ms - vurus - sut.sure);
        varlik.push([top.d + 0.7, function () { adam(top.x - 0.8, top.d + 0.7, RENK.biz, -0.1); }]);
        const g = Math.min(1, Math.max(0, (u - 0.35) / 0.6)), ge = 1 - Math.pow(1 - g, 3);
        if (sut.tur !== 'blok') { kx = kale0[0] + (sut.kx - kale0[0]) * ge; egim = ge * Math.min(1.25, Math.abs(sut.kx - kale0[0]) * 0.55) * Math.sign(sut.kx - kale0[0]); zipla = ge * (sut.tur === 'kurtaris' ? sut.hh * 0.45 : 0.3); }
        // İz
        const n = []; for (let i = 0; i <= 24; i++) n.push(yer(sut, u * i / 24)); n.forEach(function (p) { p[2] += 0.2; });
        varlik.push([topla[1] + 0.05, function () { c.strokeStyle = RENK.kaleci; c.lineWidth = 2.5; c.setLineDash([2, 6]); c.lineCap = 'round'; cizgi(n); c.setLineDash([]); c.lineCap = 'butt'; }]);
        if (u >= 1 && !sut.bitti) { sut.bitti = t; bitir(sut, t); }
      }
    } else if (!yagmur) {
      topla = [top.x, top.d, 0];
      varlik.push([top.d + 4, function () { adam(top.x - 1.7, top.d + 4.1, RENK.biz, 0); }]);
    }
    varlik.push([0, function () { kale(t); }]);
    varlik.push([kale0[1], function () { adam(kx, kale0[1], RENK.kaleci, egim, zipla); }]);
    savunma().forEach(function (s) { varlik.push([s[1], function () { adam(s[0], s[1], RENK.rakip, 0); }]); });
    if (topla) varlik.push([topla[1], function () { topCiz(topla[0], topla[1], topla[2]); }]);
    if (yagmur) {
      yagmur.liste.forEach(function (s, i) {
        const ms = t - yagmur.t0 - i * 22;
        if (ms < 0) return;
        const u = ms / s.sure;
        if (u < 1) { const p = yer(s, u); varlik.push([p[1], function () { topCiz(p[0], p[1], p[2]); }]); return; }
        if (!s.sayildi) { s.sayildi = true; if (s.tur === 'gol') yagmur.gol++; yagmur.biten++; sayacYaz(); }
        const q = s.tur === 'gol' || s.tur === 'dis' ? [s.hx, s.hd, s.hh] : sekme(s, 700);
        varlik.push([q[1], function () { topCiz(q[0], q[1], q[2], s.tur === 'gol' ? 1 : 0.35); }]);
      });
      if (yagmur.biten === 100 && !yagmur.bitti) { yagmur.bitti = true; kutlama = t; dugmeler(false); }
    }
    if (durumu === 'bekle') {
      halka(top, 1);
      if (imlec) halka(imlec, 0.5);
    }
    varlik.sort(function (a, b) { return a[0] - b[0]; }).forEach(function (v) { v[1](); });
    if (sut && sut.bitti && t - sut.bitti > 1500) { sut = null; durumu = 'bekle'; dugmeler(false); }
  }
  function halka(p, a) {
    const q = iz(p.x, p.d, 0);
    c.globalAlpha = a; c.strokeStyle = RENK.kaleci; c.lineWidth = 2;
    c.beginPath(); c.ellipse(q[0], q[1], q[2] * 0.95, q[2] * 0.4, 0, 0, 6.3); c.stroke(); c.globalAlpha = 1;
  }

  function hareketli(t) { return sut || (yagmur && !yagmur.bitti) || t - kutlama < 2700; }
  function kare(t) {
    dongu = 0;
    ciz(t);
    if (gorunur && hareketli(t)) dongu = requestAnimationFrame(kare);
  }
  function calistir() { if (!dongu) dongu = requestAnimationFrame(kare); }

  function yuzde(x) { const n = Math.round(x * 100); const m = n < 1 ? (EN ? '<1' : '<1') : n; return EN ? m + '%' : '%' + m; }
  function sayi(x) { return x.toLocaleString(EN ? 'en-GB' : 'tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
  const SON = EN ? { gol: 'Goal', kurtaris: 'Saved', dis: 'Off target', blok: 'Blocked' } : { gol: 'Gol', kurtaris: 'Kaleci kurtardı', dis: 'Dışarı', blok: 'Savunmaya takıldı' };
  function yaz(oran, baslik, metin) {
    $('sutOran').textContent = oran;
    $('sutBaslik').textContent = baslik;
    $('sutMetin').textContent = metin;
    sonuc.classList.toggle('dolu', oran !== '');
  }
  function kere(xg) {
    const n = Math.round(xg * 100);
    if (n < 1) return EN ? 'Fewer than 1 in 100 shots from here goes in' : 'Buradan çekilen 100 şuttan 1’i bile gol olmaz';
    return EN ? 'About ' + n + ' of 100 shots from here go in' : 'Buradan çekilen 100 şuttan yaklaşık ' + n + ' gol çıkar';
  }
  function bitir(s, t) {
    skor.sut++; skor.xg += s.xg;
    if (s.tur === 'gol') { skor.gol++; kutlama = t; }
    yaz(yuzde(s.xg), SON[s.tur], kere(s.xg));
    $('sutSkor').textContent = EN
      ? 'Your goals: ' + skor.gol + ' from ' + skor.sut + (skor.sut === 1 ? ' shot' : ' shots') + '. The model expected ' + sayi(skor.xg)
      : skor.sut + ' şutta ' + skor.gol + ' gol attınız. Modelin beklediği: ' + sayi(skor.xg);
  }
  function sayacYaz() {
    const b = Math.round(yagmur.xg * 100);
    yaz(String(yagmur.gol), EN ? 'goals from ' + yagmur.biten + ' shots' : yagmur.biten + ' şuttan gol', EN ? 'The model expected ' + b + '. Luck makes up the difference' : 'Model ' + b + ' gol bekliyordu, aradaki fark şans');
  }
  function dugmeler(kapali) { $('sutCek').disabled = kapali; $('sutYuz').disabled = kapali; }
  function sifirla() {
    if (yagmur) { yagmur = null; }
    sut = null; durumu = 'bekle'; kutlama = -1e9; dugmeler(false);
  }
  function cek() {
    if (durumu !== 'bekle') return;
    yagmur = null; kutlama = -1e9;
    sut = yeniSut(Math.random());
    durumu = 'sut'; imlec = null; dugmeler(true);
    const t = performance.now();
    sut.t0 = azHareket.matches ? t - 320 - sut.sure : t;
    gorunur = true; calistir();
  }
  function yuz() {
    if (durumu !== 'bekle') return;
    kutlama = -1e9;
    yagmur = { t0: performance.now(), liste: [], gol: 0, biten: 0, xg: xgHesapla(120 - top.d, top.x).xg };
    for (let i = 0; i < 100; i++) yagmur.liste.push(yeniSut(Math.random()));
    if (azHareket.matches) yagmur.t0 -= 6000;
    dugmeler(true); gorunur = true; calistir();
  }
  function tasi(x, d) {
    if (durumu !== 'bekle') return;
    if (yagmur && !yagmur.bitti) return;
    sifirla();
    top = { x: Math.min(66, Math.max(14, x)), d: Math.min(25, Math.max(3, d)) };
    if (en / boy < 1.1) top.x = Math.min(55, Math.max(25, top.x));
    yaz('', EN ? 'Ready' : 'Top hazır', EN ? 'Guess first, then shoot' : 'Önce tahmin edin, sonra vurun');
    calistir();
  }
  function yerAl(olay) {
    const k = tuval.getBoundingClientRect();
    const p = tersIz(olay.clientX - k.left, olay.clientY - k.top);
    return p && p.d > 0.5 && p.d < 40 ? p : null;
  }
  tuval.addEventListener('click', function (olay) { const p = yerAl(olay); if (p) tasi(p.x, p.d); });
  tuval.addEventListener('pointermove', function (olay) {
    if (olay.pointerType !== 'mouse' || durumu !== 'bekle') return;
    imlec = yerAl(olay); calistir();
  });
  tuval.addEventListener('pointerleave', function () { imlec = null; calistir(); });
  tuval.addEventListener('keydown', function (olay) {
    const y = { ArrowLeft: [-2, 0], ArrowRight: [2, 0], ArrowUp: [0, -2], ArrowDown: [0, 2] }[olay.key];
    if (y) { olay.preventDefault(); tasi(top.x + y[0], top.d + y[1]); } else if (olay.key === 'Enter' || olay.key === ' ') { olay.preventDefault(); cek(); }
  });
  $('sutCek').addEventListener('click', cek);
  $('sutYuz').addEventListener('click', yuz);
  document.querySelectorAll('[data-savunmaci]').forEach(function (b, i, hepsi) {
    b.addEventListener('click', function () {
      if (durumu !== 'bekle' || (yagmur && !yagmur.bitti)) return;
      durum.savunmaci = Number(b.dataset.savunmaci);
      hepsi.forEach(function (o) { o.setAttribute('aria-pressed', o === b); });
      tasi(top.x, top.d);
    });
  });
  new IntersectionObserver(function (g) { gorunur = g[0].isIntersecting; if (gorunur) calistir(); }).observe(tuval);
  new ResizeObserver(boyutla).observe(tuval);
  boyutla();
}());
