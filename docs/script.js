const SVG_NS = 'http://www.w3.org/2000/svg';

function sayiYaz(sayi, basamak) {
  return sayi.toLocaleString('tr-TR', { minimumFractionDigits: basamak, maximumFractionDigits: basamak });
}

document.getElementById('yil').textContent = new Date().getFullYear();

// 1. xG modeli
// Katsayılar xg_model.pkl dosyasındaki lojistik regresyondan alınmıştır.
// Model yeniden eğitilirse bu üç sayı da güncellenmelidir.
const MODEL = { sabit: -2.1287372986778452, mesafe: -0.049009179588919365, aci: 0.023031591925719835 };

function xgHesapla(x, y) {
  const dx = 120 - x;
  const dy = Math.abs(40 - y);
  const mesafe = Math.sqrt(dx * dx + dy * dy);
  const aci = Math.atan2(8 * dx, dx * dx + dy * dy - 16) * 180 / Math.PI;
  const z = MODEL.sabit + MODEL.mesafe * mesafe + MODEL.aci * aci;
  return { mesafe: mesafe, aci: aci, xg: 1 / (1 + Math.exp(-z)) };
}

// 2. Girişteki şut haritası: 2022 Dünya Kupası finali (StatsBomb açık verisi, maç 3869685)
// [dakika, takım, oyuncu, x, y, gol, penaltı]
const FINAL_SUTLARI = [
  [5, 'A', 'Mac Allister', 92.4, 30.0, 0, 0], [8, 'A', 'De Paul', 99.2, 47.9, 0, 0],
  [17, 'A', 'Di María', 103.1, 34.6, 0, 0], [23, 'A', 'Messi', 108.0, 40.0, 1, 1],
  [32, 'A', 'Mac Allister', 94.3, 23.5, 0, 0], [36, 'A', 'Di María', 111.8, 32.1, 1, 0],
  [49, 'A', 'De Paul', 103.3, 52.3, 0, 0], [59, 'A', 'Julián Álvarez', 110.5, 24.9, 0, 0],
  [60, 'A', 'Messi', 109.7, 46.0, 0, 0], [68, 'F', 'Kolo Muani', 113.4, 34.6, 0, 0],
  [71, 'F', 'Mbappé', 102.5, 27.9, 0, 0], [72, 'A', 'Enzo Fernández', 98.9, 32.2, 0, 0],
  [80, 'F', 'Mbappé', 108.0, 40.0, 1, 1], [81, 'F', 'Mbappé', 104.8, 30.1, 1, 0],
  [84, 'A', 'Enzo Fernández', 92.2, 35.9, 0, 0], [93, 'F', 'Mbappé', 95.9, 32.2, 0, 0],
  [94, 'F', 'Rabiot', 108.9, 28.5, 0, 0], [97, 'A', 'Messi', 96.2, 40.9, 0, 0],
  [93, 'A', 'Mac Allister', 98.2, 23.8, 0, 0], [100, 'F', 'Fofana', 89.8, 39.9, 0, 0],
  [105, 'A', 'Lautaro Martínez', 108.8, 45.3, 0, 0], [105, 'A', 'Montiel', 96.3, 49.4, 0, 0],
  [106, 'A', 'Lautaro Martínez', 105.1, 33.5, 0, 0], [107, 'A', 'Messi', 103.6, 55.8, 0, 0],
  [108, 'A', 'Lautaro Martínez', 114.4, 52.0, 0, 0], [108, 'A', 'Messi', 116.6, 43.0, 1, 0],
  [116, 'F', 'Mbappé', 101.4, 26.6, 0, 0], [118, 'F', 'Mbappé', 108.0, 40.0, 1, 1],
  [123, 'F', 'Kolo Muani', 103.7, 45.1, 0, 0], [123, 'A', 'Lautaro Martínez', 110.8, 41.6, 0, 0]
];

function sutHaritasiniCiz() {
  const svg = document.getElementById('sutHaritasi');
  const katman = document.getElementById('sutlar');
  const bilgi = document.getElementById('sutBilgi');

  const sutlar = FINAL_SUTLARI.map(function (s) {
    const fransa = s[1] === 'F';
    return {
      dakika: s[0], takim: s[1], oyuncu: s[2], gol: s[5] === 1, penalti: s[6] === 1,
      // Fransa'nın şutları sol kaleye gelecek şekilde çevrilir
      cx: fransa ? 120 - s[3] : s[3],
      cy: fransa ? 80 - s[4] : s[4],
      xg: xgHesapla(s[3], s[4]).xg
    };
  });

  // Aynı noktadan atılan penaltılar üst üste binmesin diye ikincisi yana kaydırılır
  const penaltiSayisi = { A: 0, F: 0 };
  sutlar.forEach(function (s) {
    if (s.penalti) s.cx += (s.takim === 'F' ? 1 : -1) * 3 * penaltiSayisi[s.takim]++;
  });

  // Büyük daireler altta kalsın diye önce onlar çizilir
  sutlar.sort(function (a, b) { return b.xg - a.xg; });

  sutlar.forEach(function (s) {
    let sekil;
    if (s.penalti) {
      sekil = document.createElementNS(SVG_NS, 'path');
      sekil.setAttribute('d', 'M' + s.cx + ' ' + (s.cy - 2.4) + 'l2.4 2.4l-2.4 2.4l-2.4 -2.4z');
    } else {
      sekil = document.createElementNS(SVG_NS, 'circle');
      sekil.setAttribute('cx', s.cx);
      sekil.setAttribute('cy', s.cy);
      sekil.setAttribute('r', (Math.sqrt(s.xg) * 6).toFixed(2));
    }
    sekil.setAttribute('class', 'sut ' + s.takim + (s.gol ? ' gol' : ''));
    katman.appendChild(sekil);
    s.sekil = sekil;
  });

  function enYakiniSec(olay) {
    const kutu = svg.getBoundingClientRect();
    const alan = svg.viewBox.baseVal;
    const px = alan.x + (olay.clientX - kutu.left) / kutu.width * alan.width;
    const py = alan.y + (olay.clientY - kutu.top) / kutu.height * alan.height;
    let secilen = null;
    let enKisa = 9;
    sutlar.forEach(function (s) {
      s.sekil.classList.remove('secili');
      const uzaklik = Math.hypot(s.cx - px, s.cy - py);
      if (uzaklik < enKisa) {
        enKisa = uzaklik;
        secilen = s;
      }
    });
    if (!secilen) return;
    secilen.sekil.classList.add('secili');
    bilgi.textContent = secilen.dakika + '. dakika, ' + secilen.oyuncu + ': ' +
      (secilen.penalti ? 'penaltı golü' : (secilen.gol ? 'gol' : 'gol değil') + ', xG ' + sayiYaz(secilen.xg, 2));
  }

  svg.addEventListener('pointermove', enYakiniSec);
  svg.addEventListener('click', enYakiniSec);
}

// 3. Tıklanabilir saha. Kale yukarıda: ekranda yatay eksen Y, dikey eksen 120 - X.
const BANTLAR = [
  { ust: 0.05, renk: [232, 222, 200] },
  { ust: 0.10, renk: [219, 193, 157] },
  { ust: 0.20, renk: [194, 151, 107] },
  { ust: 0.40, renk: [156, 104, 60] },
  { ust: 1.01, renk: [110, 66, 35] }
];

function xgAlaniniBoya() {
  const tuval = document.getElementById('xgAlani');
  const cizim = tuval.getContext('2d');
  const resim = cizim.createImageData(tuval.width, tuval.height);
  let i = 0;
  for (let satir = 0; satir < tuval.height; satir++) {
    // SVG'nin üstünde kale için 3 birimlik boşluk var
    const x = 120 - ((satir + 0.5) / tuval.height * 63 - 3);
    for (let sutun = 0; sutun < tuval.width; sutun++) {
      const y = (sutun + 0.5) / tuval.width * 80;
      let renk = [245, 239, 230];
      if (x < 120) {
        const xg = xgHesapla(x, y).xg;
        renk = BANTLAR.find(function (b) { return xg < b.ust; }).renk;
      }
      resim.data[i++] = renk[0];
      resim.data[i++] = renk[1];
      resim.data[i++] = renk[2];
      resim.data[i++] = 255;
    }
  }
  cizim.putImageData(resim, 0, 0);
}

const sutX = document.getElementById('sutX');
const sutY = document.getElementById('sutY');

function sutuGoster(x, y) {
  const sonuc = xgHesapla(x, y);
  const ust = 120 - x;

  document.getElementById('sutNoktasi').setAttribute('cx', y);
  document.getElementById('sutNoktasi').setAttribute('cy', ust);
  document.getElementById('gorusUcgeni').setAttribute('d', 'M' + y + ' ' + ust + 'L36 0L44 0Z');

  document.getElementById('xgDeger').textContent = sayiYaz(sonuc.xg, 2);
  document.getElementById('xgMesafe').textContent = sayiYaz(sonuc.mesafe, 1) + ' birim';
  document.getElementById('xgAci').textContent = sayiYaz(sonuc.aci, 1) + '°';
  document.getElementById('xgYorum').textContent =
    'Model, bu noktadan çekilen 100 şuttan yaklaşık ' + Math.round(sonuc.xg * 100) + ' gol bekliyor.';
}

function sahayaTikla(olay) {
  const kutu = document.getElementById('xgSaha').getBoundingClientRect();
  let y = (olay.clientX - kutu.left) / kutu.width * 80;
  let x = 120 - ((olay.clientY - kutu.top) / kutu.height * 63 - 3);
  x = Math.round(Math.min(119.5, Math.max(60, x)) * 2) / 2;
  y = Math.round(Math.min(80, Math.max(0, y)) * 2) / 2;
  sutX.value = x;
  sutY.value = y;
  sutuGoster(x, y);
}

function koordinatDegisti() {
  if (sutX.value === '' || sutY.value === '' || !sutX.checkValidity() || !sutY.checkValidity()) return;
  sutuGoster(parseFloat(sutX.value), parseFloat(sutY.value));
}

const xgSaha = document.getElementById('xgSaha');
xgSaha.addEventListener('click', sahayaTikla);
xgSaha.addEventListener('pointermove', function (olay) {
  // Fare basılıyken nokta sürüklenebilir
  if (olay.pointerType === 'mouse' && olay.buttons === 1) sahayaTikla(olay);
});
sutX.addEventListener('input', koordinatDegisti);
sutY.addEventListener('input', koordinatDegisti);

// 4. Pozisyon rolleri
const ROLLER = {
  GK: ['Kaleci: süpürücü ve ilk oyun kurucu', 'Geleneksel refleks kaleciliğinin ötesinde, geriden oyun başlatan modern rol.', 'Ayak kullanımı, PSxG, süpürücü kaleci aksiyonları'],
  CB: ['Stoper: oyun kurucu ve savunmacı', 'Geriden oyun kurma ve savunma hattını yönetme sorumluluğu.', 'İlerletici pas, hava topu, rest defense'],
  FB: ['Bek / kanat bek: koridor dinamosu', 'Kenar koridorlarını savunmada ve hücumda kullanan dinamik oyuncu.', 'İçe kat eden koşular, xA üretimi, bire bir savunma'],
  DM: ['Defansif orta saha: 6 numara', 'Oyun temposunun kontrolü ve rakip baskısına karşı direnç merkezi.', 'Pres direnci, top kazanma, half-space kapama'],
  CM: ['Merkez orta saha: 8 numara', 'İki ceza sahası arasında bağlantı kuran ve top taşıyan oyuncu.', 'İlerletici taşıma, ön pres, bağlantı pasları'],
  AM: ['Ofansif orta saha: 10 numara', 'Ceza sahası önü hakimiyeti ve son pas üretimiyle öne çıkan rol.', 'Half-space kullanımı, kilit pas, skor tehdidi'],
  WG: ['Kanat forvet: skor ve izolasyon', 'Bire birde etkili, içe kat eden kenar hücum oyuncusu.', 'Bire bir dribling, iç koridor koşuları, xG üretimi'],
  ST: ['Santrafor: 9 numara', 'İlk baskı hattını kuran ve ceza sahasında bitiricilik sağlayan oyuncu.', 'Bağlantı oyunu, xG verimliliği, kör nokta koşuları']
};

function rolGoster(kod) {
  document.querySelectorAll('.rol-dugmeleri button').forEach(function (dugme) {
    dugme.setAttribute('aria-pressed', dugme.dataset.rol === kod);
  });
  document.getElementById('rolBaslik').textContent = ROLLER[kod][0];
  document.getElementById('rolAciklama').textContent = ROLLER[kod][1];
  document.getElementById('rolOlcut').textContent = 'Temel ölçütler: ' + ROLLER[kod][2];
}

document.querySelectorAll('.rol-dugmeleri button').forEach(function (dugme) {
  dugme.addEventListener('click', function () { rolGoster(dugme.dataset.rol); });
});

// 5. Turnuva filtresi
document.getElementById('turnuvaFiltre').addEventListener('change', function (olay) {
  const secilen = olay.target.value;
  document.querySelectorAll('#turnuvaTablosu tbody tr').forEach(function (satir) {
    satir.hidden = secilen !== 'tumu' && satir.dataset.grup !== secilen;
  });
});

// 6. Telefon menüsü
const menu = document.getElementById('ustMenu');
const menuDugmesi = document.getElementById('menuDugmesi');

function menuyuAyarla(acik) {
  menu.classList.toggle('acik', acik);
  menuDugmesi.setAttribute('aria-expanded', acik);
  menuDugmesi.textContent = acik ? 'Kapat' : 'Menü';
}

menuDugmesi.addEventListener('click', function () {
  menuyuAyarla(!menu.classList.contains('acik'));
});
menu.addEventListener('click', function (olay) {
  if (olay.target.tagName === 'A') menuyuAyarla(false);
});
document.addEventListener('keydown', function (olay) {
  if (olay.key === 'Escape' && menu.classList.contains('acik')) {
    menuyuAyarla(false);
    menuDugmesi.focus();
  }
});

// 7. İletişim formu: mesaj Web3Forms üzerinden e-postaya iletilir
const form = document.getElementById('iletisimFormu');
const formSonuc = document.getElementById('formSonuc');

function alanHatasi(alan, metin) {
  document.getElementById(alan.id + 'Hata').textContent = metin;
  if (metin) {
    alan.setAttribute('aria-invalid', 'true');
  } else {
    alan.removeAttribute('aria-invalid');
  }
  return metin !== '';
}

function formuKontrolEt() {
  const ad = document.getElementById('adSoyad');
  const eposta = document.getElementById('eposta');
  const konu = document.getElementById('konu');
  const mesaj = document.getElementById('mesaj');

  const hatalilar = [
    [ad, ad.value.trim().length < 3 ? 'Ad soyad en az 3 karakter olmalı.' : ''],
    [eposta, /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(eposta.value.trim()) ? '' : 'Geçerli bir e-posta adresi girin.'],
    [konu, konu.value === '' ? 'Bir konu seçin.' : ''],
    [mesaj, mesaj.value.trim().length < 10 ? 'Mesaj en az 10 karakter olmalı.' : '']
  ].filter(function (k) { return alanHatasi(k[0], k[1]); });

  if (hatalilar.length > 0) hatalilar[0][0].focus();
  return hatalilar.length === 0;
}

form.addEventListener('submit', async function (olay) {
  olay.preventDefault();
  formSonuc.textContent = '';
  if (!formuKontrolEt()) return;

  const dugme = form.querySelector('button[type="submit"]');
  dugme.disabled = true;
  dugme.textContent = 'Gönderiliyor…';

  try {
    const veri = Object.fromEntries(new FormData(form));
    veri.subject = 'Site mesajı: ' + veri.konu;
    const yanit = await fetch(form.action, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify(veri)
    });
    const sonuc = await yanit.json();
    if (!yanit.ok || !sonuc.success) throw new Error(sonuc.message);
    formSonuc.className = 'form-bilgi basarili';
    formSonuc.textContent = 'Mesajınız gönderildi. Teşekkürler!';
    form.reset();
  } catch (hata) {
    formSonuc.className = 'form-bilgi hata';
    formSonuc.textContent = 'Mesaj gönderilemedi. Yazdıklarınız duruyor, biraz sonra yeniden deneyin.';
  }

  dugme.disabled = false;
  dugme.textContent = 'Mesajı gönder';
});

form.noValidate = true;
sutHaritasiniCiz();
xgAlaniniBoya();
sutuGoster(108, 40);
rolGoster('GK');
