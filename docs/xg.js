const XG_EN = document.documentElement.lang === 'en';

function sayiYaz(sayi, basamak) {
  return sayi.toLocaleString(XG_EN ? 'en-GB' : 'tr-TR', { minimumFractionDigits: basamak, maximumFractionDigits: basamak });
}

// xG modeli
// Katsayılar uygulamadaki modeller/xg_model.json dosyasından alınmıştır.
// Model yeniden eğitilirse buradaki sayılar da güncellenmelidir.
const MODEL = {
  sabit: -5.971029660017533,
  uzaklik: -0.1377888562638591,
  logUzaklik: 1.9639555079196307,
  aci: 0.04823518398937247,
  kafa: -0.6500022150369835,
  baski: -0.2931882381505416,
  karsiKarsiya: 0.43050685197999033,
  yoldakiSavunmaci: -0.3521754792396672,
  yakinSavunmaci: -0.26906177768482603,
  kaleciKaleye: 0.08039419235107997,
  kaleciSuta: -0.02738724875563764,
  kaleciYolda: -0.28329071407251577
};

const durum = { savunmaci: 1, kafa: 0, baski: 0, karsiKarsiya: 0 };

function xgHesapla(x, y) {
  const dx = 120 - x;
  const dy = Math.abs(40 - y);
  const mesafe = Math.sqrt(dx * dx + dy * dy);
  const aci = Math.atan2(8 * dx, dx * dx + dy * dy - 16) * 180 / Math.PI;
  // Kalecinin yeri sorulmaz: şut yolunda, kaleden en çok 3,2 birim önde kabul edilir
  const kaleci = Math.min(3.2, mesafe / 2);
  const z = MODEL.sabit + MODEL.uzaklik * mesafe + MODEL.logUzaklik * Math.log(mesafe + 1) + MODEL.aci * aci +
    MODEL.kafa * durum.kafa + (MODEL.baski + MODEL.yakinSavunmaci) * durum.baski +
    MODEL.karsiKarsiya * durum.karsiKarsiya + MODEL.yoldakiSavunmaci * durum.savunmaci +
    MODEL.kaleciKaleye * kaleci + MODEL.kaleciSuta * (mesafe - kaleci) + MODEL.kaleciYolda;
  return { mesafe: mesafe, aci: aci, xg: 1 / (1 + Math.exp(-z)) };
}

// Tıklanabilir saha. Kale yukarıda: ekranda yatay eksen Y, dikey eksen 120 - X.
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
  document.getElementById('xgMesafe').textContent = sayiYaz(sonuc.mesafe, 1) + (XG_EN ? ' units' : ' birim');
  document.getElementById('xgAci').textContent = sayiYaz(sonuc.aci, 1) + '°';
  const gol = Math.round(sonuc.xg * 100);
  document.getElementById('xgYorum').textContent = XG_EN
    ? 'Out of 100 shots like this, the model expects ' + (gol < 1 ? 'less than one goal.' : 'about ' + gol + (gol === 1 ? ' goal.' : ' goals.'))
    : 'Model, böyle 100 şuttan ' + (gol < 1 ? 'birden az' : 'yaklaşık ' + gol) + ' gol bekliyor.';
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

// Şutun koşulları: harita ve sonuç birlikte değişir
function kosulDegisti(olay) {
  const kutu = olay.target;
  if (kutu.name === 'savunmaci') {
    durum.savunmaci = Number(kutu.value);
    // Yolda savunmacı varsa kaleciyle karşı karşıya değildir
    if (durum.savunmaci > 0) document.getElementById('kosulKarsi').checked = false;
  } else if (kutu.id === 'kosulKarsi' && kutu.checked) {
    document.getElementById('sav0').checked = true;
    durum.savunmaci = 0;
  }
  durum.kafa = Number(document.getElementById('kosulKafa').checked);
  durum.baski = Number(document.getElementById('kosulBaski').checked);
  durum.karsiKarsiya = Number(document.getElementById('kosulKarsi').checked);
  xgAlaniniBoya();
  koordinatDegisti();
}
document.getElementById('xgKosul').addEventListener('change', kosulDegisti);
document.getElementById('xgKosul').reset();

xgAlaniniBoya();
sutuGoster(108, 40);
