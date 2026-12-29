// Tıklanabilir saha. Kale yukarıda: ekranda yatay eksen Y, dikey eksen 120 - X.
const BANTLAR = [
  { ust: 0.05, renk: [247, 236, 224] },
  { ust: 0.10, renk: [243, 205, 168] },
  { ust: 0.20, renk: [235, 159, 99] },
  { ust: 0.40, renk: [196, 102, 42] },
  { ust: 1.01, renk: [126, 59, 23] }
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
      let renk = [251, 248, 243];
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
