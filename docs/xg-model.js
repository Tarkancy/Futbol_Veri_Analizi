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
