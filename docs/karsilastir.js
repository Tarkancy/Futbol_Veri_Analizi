// Oyuncu karşılaştırma. Veri: oyuncular-2022.json
// [ad, takım, mevki, dakika, gol, penaltı golü, asist, [90 dk değerleri], [mevki içindeki yüzdelikler], puan]
const KARS_EN = document.documentElement.lang === 'en';
const OLCUT = KARS_EN
  ? ['Non-penalty xG', 'Shots', 'xA', 'Key passes', 'xT', 'Progressive passes', 'Dribbles', 'Pressures', 'Ball wins']
  : ['Penaltısız xG', 'Şut', 'xA', 'Kilit pas', 'xT', 'İlerletici pas', 'Çalım', 'Pres', 'Top kazanma'];
const MEVKI = KARS_EN
  ? { CB: 'Centre-back', FB: 'Full-back', MID: 'Midfield', WG: 'Winger / no. 10', ST: 'Striker' }
  : { CB: 'Stoper', FB: 'Bek', MID: 'Orta saha', WG: 'Kanat / 10 numara', ST: 'Santrafor' };
const HAZIR = [['Lionel Messi', 'Kylian Mbappé'], ['Enzo Fernández', 'Aurélien Tchouaméni'], ['Achraf Hakimi', 'Theo Hernández'], ['Olivier Giroud', 'Julián Álvarez']];
const NS = 'http://www.w3.org/2000/svg';
const radar = document.getElementById('radar');
const secA = document.getElementById('oyuncuA');
const secB = document.getElementById('oyuncuB');
let oyuncular = [];
let takimlar = {};
const azHareket = matchMedia('(prefers-reduced-motion: reduce)');

function sayi(n, basamak) {
  return n.toLocaleString(KARS_EN ? 'en-GB' : 'tr-TR', { minimumFractionDigits: basamak, maximumFractionDigits: basamak });
}

function sekil(ad, ozellik, metin) {
  const e = document.createElementNS(NS, ad);
  Object.keys(ozellik).forEach(function (k) { e.setAttribute(k, ozellik[k]); });
  if (metin) e.textContent = metin;
  radar.appendChild(e);
}

function nokta(i, uzunluk) {
  const a = -Math.PI / 2 + i * 2 * Math.PI / OLCUT.length;
  return [Math.cos(a) * uzunluk, Math.sin(a) * uzunluk];
}

function cokgen(degerler) {
  return degerler.map(function (d, i) {
    return nokta(i, d * 0.44).map(function (n) { return n.toFixed(2); }).join(',');
  }).join(' ');
}

function radarKur() {
  radar.replaceChildren();
  [25, 50, 75, 100].forEach(function (h) {
    sekil('polygon', { class: 'halka', points: cokgen(OLCUT.map(function () { return h; })) });
  });
  OLCUT.forEach(function (ad, i) {
    const uc = nokta(i, 44);
    const yazi = nokta(i, 49);
    sekil('line', { class: 'halka', x1: 0, y1: 0, x2: uc[0], y2: uc[1] });
    const hiza = Math.abs(yazi[0]) < 4 ? 'middle' : (yazi[0] > 0 ? 'start' : 'end');
    sekil('text', { x: yazi[0], y: yazi[1] + 1.6, 'text-anchor': hiza }, ad);
  });
  sekil('polygon', { class: 'alan a' });
  sekil('polygon', { class: 'alan b' });
}

// Radar, önceki oyuncunun şeklinden yenisine akar
let simdiki = null;
let kare = 0;
function radarCiz(a, b) {
  if (!simdiki) radarKur();
  const alanlar = radar.querySelectorAll('.alan');
  const hedef = [a[8], b[8]];
  const bas = simdiki || hedef;
  const t0 = performance.now();
  const sure = simdiki && !azHareket.matches ? 420 : 0;
  cancelAnimationFrame(kare);
  function adim(t) {
    const u = sure ? Math.min(1, Math.max(0, (t - t0) / sure)) : 1;
    const e = 1 - Math.pow(1 - u, 4);
    simdiki = hedef.map(function (h, k) {
      return h.map(function (d, i) { return bas[k][i] + (d - bas[k][i]) * e; });
    });
    simdiki.forEach(function (d, k) { alanlar[k].setAttribute('points', cokgen(d)); });
    if (u < 1) kare = requestAnimationFrame(adim);
  }
  adim(t0);
}

// Satırlar bir kez kurulur, sonra yalnızca değerleri değişir; çubuklar böylece akar
const govde = document.getElementById('karsGovde');
function satirKur(ad, cubuklu) {
  const tr = govde.insertRow();
  tr.insertCell();
  const th = document.createElement('th');
  th.scope = 'row';
  th.textContent = ad;
  if (cubuklu) {
    const c = document.createElement('span');
    c.className = 'cubuk';
    c.append(document.createElement('i'), document.createElement('i'));
    th.appendChild(c);
  }
  tr.appendChild(th);
  tr.insertCell();
}

function satirYaz(tr, a, b, fark, yuzde) {
  tr.cells[0].textContent = a;
  tr.cells[2].textContent = b;
  tr.cells[0].classList.toggle('onde', fark > 0);
  tr.cells[2].classList.toggle('onde', fark < 0);
  tr.querySelectorAll('.cubuk i').forEach(function (c, k) {
    c.style.setProperty('--d', yuzde[k] / 100);
  });
}

function golYaz(o) {
  if (o[5] === 0) return String(o[4]);
  return o[4] + (KARS_EN ? ' (' + o[5] + ' pen.)' : ' (' + o[5] + ' pen.)');
}

function karsilastir() {
  const a = oyuncular[secA.dataset.sira];
  const b = oyuncular[secB.dataset.sira];
  radarCiz(a, b);
  document.getElementById('baslikA').textContent = a[0];
  document.getElementById('baslikB').textContent = b[0];
  document.getElementById('bilgiA').textContent = kunye(a);
  document.getElementById('bilgiB').textContent = kunye(b);
  const r = govde.rows;
  satirYaz(r[0], sayi(a[9], 2), sayi(b[9], 2), a[9] - b[9]);
  satirYaz(r[1], golYaz(a), golYaz(b), a[4] - b[4]);
  satirYaz(r[2], a[6], b[6], a[6] - b[6]);
  OLCUT.forEach(function (ad, i) {
    satirYaz(r[3 + i], sayi(a[7][i], 2), sayi(b[7][i], 2), a[7][i] - b[7][i], [a[8][i], b[8][i]]);
  });
  document.querySelectorAll('#hazir button').forEach(function (d, i) {
    d.setAttribute('aria-pressed', HAZIR[i][0] === a[0] && HAZIR[i][1] === b[0]);
  });
  document.getElementById('karsDurum').textContent = '';
  const adres = new URLSearchParams({ a: a[0], b: b[0] });
  history.replaceState(null, '', '?' + adres.toString());
}

function sira(ad) {
  return oyuncular.findIndex(function (o) { return o[0] === ad; });
}

function takim(o) { return KARS_EN ? o[1] : takimlar[o[1]]; }

function kunye(o) {
  return takim(o) + ', ' + MEVKI[o[2]].toLocaleLowerCase(KARS_EN ? 'en' : 'tr') + ', ' + o[3] + (KARS_EN ? ' minutes' : ' dakika');
}

// "Mbappe" yazınca Mbappé, "turkiye" yazınca Türkiye bulunsun
function duz(m) {
  return m.replace(/İ/g, 'i').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/ı/g, 'i').replace(/ø/g, 'o').replace(/ł/g, 'l').replace(/đ/g, 'd').replace(/ß/g, 'ss').replace(/[’'.-]/g, ' ');
}

function sec(kutu, i) {
  kutu.dataset.sira = i;
  kutu.value = oyuncular[i][0];
}

// Yazarak aranan oyuncu listesi (ARIA combobox)
function seciciKur(kutu, liste) {
  let etkin = -1;
  const secenekler = function () { return liste.querySelectorAll('[role="option"]'); };
  function kapat() {
    liste.hidden = true;
    etkin = -1;
    kutu.setAttribute('aria-expanded', 'false');
    kutu.removeAttribute('aria-activedescendant');
  }
  function etkinYap(i) {
    const s = secenekler();
    if (!s.length) return;
    if (s[etkin]) { s[etkin].classList.remove('etkin'); s[etkin].setAttribute('aria-selected', 'false'); }
    etkin = (i + s.length) % s.length;
    s[etkin].classList.add('etkin');
    s[etkin].setAttribute('aria-selected', 'true');
    s[etkin].scrollIntoView({ block: 'nearest' });
    kutu.setAttribute('aria-activedescendant', s[etkin].id);
  }
  function ac(sorgu) {
    const parcalar = duz(sorgu).split(/\s+/).filter(Boolean);
    const bulunan = oyuncular.map(function (o, i) { return i; }).filter(function (i) {
      return parcalar.every(function (p) { return oyuncular[i].arama.includes(' ' + p); });
    });
    liste.replaceChildren();
    bulunan.forEach(function (i) {
      const li = document.createElement('li');
      li.id = liste.id + '-' + i;
      li.setAttribute('role', 'option');
      li.setAttribute('aria-selected', 'false');
      li.dataset.sira = i;
      const ad = document.createElement('strong');
      ad.textContent = oyuncular[i][0];
      const alt = document.createElement('span');
      alt.textContent = kunye(oyuncular[i]);
      li.append(ad, alt);
      liste.appendChild(li);
    });
    if (!bulunan.length) {
      const li = document.createElement('li');
      li.className = 'bos';
      li.textContent = KARS_EN ? 'No player found' : 'Oyuncu bulunamadı';
      liste.appendChild(li);
    }
    liste.hidden = false;
    liste.scrollTop = 0;
    etkin = -1;
    kutu.setAttribute('aria-expanded', 'true');
    kutu.removeAttribute('aria-activedescendant');
    if (parcalar.length) etkinYap(0);
  }
  function kabul(i) {
    sec(kutu, i);
    kapat();
    karsilastir();
  }
  kutu.addEventListener('focus', function () { kutu.select(); });
  kutu.addEventListener('click', function () { if (liste.hidden) { kutu.select(); ac(''); } });
  kutu.addEventListener('input', function () { ac(kutu.value); });
  kutu.addEventListener('blur', function () {
    kapat();
    kutu.value = oyuncular[kutu.dataset.sira][0];
  });
  kutu.addEventListener('keydown', function (olay) {
    if (olay.key === 'ArrowDown' || olay.key === 'ArrowUp') {
      olay.preventDefault();
      if (liste.hidden) ac('');
      etkinYap(etkin < 0 && olay.key === 'ArrowUp' ? -1 : etkin + (olay.key === 'ArrowDown' ? 1 : -1));
    } else if (olay.key === 'Enter' && !liste.hidden) {
      olay.preventDefault();
      if (etkin >= 0) kabul(secenekler()[etkin].dataset.sira);
    } else if (olay.key === 'Escape' && !liste.hidden) {
      kapat();
      kutu.value = oyuncular[kutu.dataset.sira][0];
    }
  });
  // Tıklama, kutu odağını kaybetmeden işlensin
  liste.addEventListener('mousedown', function (olay) { olay.preventDefault(); });
  liste.addEventListener('click', function (olay) {
    const li = olay.target.closest('[role="option"]');
    if (li) kabul(li.dataset.sira);
  });
}

fetch(document.getElementById('kars').dataset.veri)
  .then(function (y) { return y.json(); })
  .then(function (veri) {
    oyuncular = veri.oyuncular;
    takimlar = veri.takimlar;
    oyuncular.forEach(function (o) { o.arama = ' ' + duz(o[0] + ' ' + takim(o) + ' ' + MEVKI[o[2]]); });
    (KARS_EN ? ['Rating', 'Goals', 'Assists'] : ['Puan', 'Gol', 'Asist']).forEach(function (ad) { satirKur(ad, false); });
    OLCUT.forEach(function (ad) { satirKur(ad, true); });
    const adres = new URLSearchParams(location.search);
    const a = sira(adres.get('a'));
    const b = sira(adres.get('b'));
    sec(secA, a >= 0 ? a : sira(HAZIR[0][0]));
    sec(secB, b >= 0 ? b : sira(HAZIR[0][1]));
    HAZIR.forEach(function (cift) {
      const d = document.createElement('button');
      d.type = 'button';
      d.textContent = cift[0].split(' ').pop() + ' - ' + cift[1].split(' ').pop();
      d.addEventListener('click', function () {
        sec(secA, sira(cift[0]));
        sec(secB, sira(cift[1]));
        karsilastir();
      });
      document.getElementById('hazir').appendChild(d);
    });
    seciciKur(secA, document.getElementById('listeA'));
    seciciKur(secB, document.getElementById('listeB'));
    karsilastir();
  })
  .catch(function () {
    document.getElementById('karsDurum').textContent = KARS_EN ? 'Player data could not be loaded. Please refresh the page.' : 'Oyuncu verisi yüklenemedi. Sayfayı yenileyin.';
  });

document.getElementById('karsPaylas').addEventListener('click', function () {
  navigator.clipboard.writeText(location.href).then(function () {
    document.getElementById('karsDurum').textContent = KARS_EN ? 'Link copied.' : 'Bağlantı kopyalandı.';
  }, function () {
    document.getElementById('karsDurum').textContent = KARS_EN ? 'Copy the link from the address bar.' : 'Bağlantıyı adres çubuğundan kopyalayın.';
  });
});
