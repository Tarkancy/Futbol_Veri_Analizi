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

function radarCiz(a, b) {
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
  sekil('polygon', { class: 'alan a', points: cokgen(a[8]) });
  sekil('polygon', { class: 'alan b', points: cokgen(b[8]) });
}

function satir(ad, a, b) {
  const tr = document.createElement('tr');
  const th = document.createElement('th');
  th.scope = 'row';
  th.textContent = ad;
  tr.appendChild(th);
  [a, b].forEach(function (d) {
    const td = document.createElement('td');
    td.className = 'sayi';
    td.textContent = d;
    tr.appendChild(td);
  });
  return tr;
}

function golYaz(o) {
  if (o[5] === 0) return String(o[4]);
  return o[4] + (KARS_EN ? ' (' + o[5] + ' pen.)' : ' (' + o[5] + ' pen.)');
}

function karsilastir() {
  const a = oyuncular[secA.value];
  const b = oyuncular[secB.value];
  radarCiz(a, b);
  document.getElementById('baslikA').textContent = a[0];
  document.getElementById('baslikB').textContent = b[0];
  const govde = document.getElementById('karsGovde');
  govde.replaceChildren(
    satir(KARS_EN ? 'Position' : 'Mevki', MEVKI[a[2]], MEVKI[b[2]]),
    satir(KARS_EN ? 'Rating' : 'Puan', sayi(a[9], 2), sayi(b[9], 2)),
    satir(KARS_EN ? 'Minutes' : 'Dakika', a[3], b[3]),
    satir(KARS_EN ? 'Goals' : 'Gol', golYaz(a), golYaz(b)),
    satir(KARS_EN ? 'Assists' : 'Asist', a[6], b[6])
  );
  OLCUT.forEach(function (ad, i) {
    govde.appendChild(satir(ad, sayi(a[7][i], 2), sayi(b[7][i], 2)));
  });
  document.getElementById('karsDurum').textContent = '';
  const adres = new URLSearchParams({ a: a[0], b: b[0] });
  history.replaceState(null, '', '?' + adres.toString());
}

function sira(ad) {
  return oyuncular.findIndex(function (o) { return o[0] === ad; });
}

function doldur(kutu, takimlar) {
  const gruplar = {};
  oyuncular.forEach(function (o, i) {
    const takim = KARS_EN ? o[1] : takimlar[o[1]];
    if (!gruplar[takim]) {
      gruplar[takim] = document.createElement('optgroup');
      gruplar[takim].label = takim;
    }
    gruplar[takim].appendChild(new Option(o[0], i));
  });
  Object.keys(gruplar).sort(function (x, y) { return x.localeCompare(y, KARS_EN ? 'en' : 'tr'); })
    .forEach(function (t) { kutu.appendChild(gruplar[t]); });
}

fetch(document.getElementById('kars').dataset.veri)
  .then(function (y) { return y.json(); })
  .then(function (veri) {
    oyuncular = veri.oyuncular;
    doldur(secA, veri.takimlar);
    doldur(secB, veri.takimlar);
    const adres = new URLSearchParams(location.search);
    const a = sira(adres.get('a'));
    const b = sira(adres.get('b'));
    secA.value = a >= 0 ? a : sira(HAZIR[0][0]);
    secB.value = b >= 0 ? b : sira(HAZIR[0][1]);
    HAZIR.forEach(function (cift) {
      const d = document.createElement('button');
      d.type = 'button';
      d.textContent = cift[0].split(' ').pop() + ' - ' + cift[1].split(' ').pop();
      d.addEventListener('click', function () {
        secA.value = sira(cift[0]);
        secB.value = sira(cift[1]);
        karsilastir();
      });
      document.getElementById('hazir').appendChild(d);
    });
    secA.addEventListener('change', karsilastir);
    secB.addEventListener('change', karsilastir);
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
