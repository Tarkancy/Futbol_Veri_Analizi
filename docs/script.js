// Sayfa yüklendiğinde başlangıç değerlerini göster
let yilAlani = document.getElementById('yil');
if (yilAlani) {
  yilAlani.textContent = new Date().getFullYear();
}

rolGoster();
xgHesapla();

// 1. xG (Beklenen Gol) Hesaplama Fonksiyonu
function xgHesapla() {
  let xDeger = parseFloat(document.getElementById('sutX').value);
  let yDeger = parseFloat(document.getElementById('sutY').value);
  let vurus = document.getElementById('vurusTipi').value;
  let sonucKutusu = document.getElementById('xgSonuc');

  if (isNaN(xDeger) || isNaN(yDeger) || xDeger < 60 || xDeger >= 120 || yDeger < 0 || yDeger > 80) {
    sonucKutusu.innerHTML = '<p>Lütfen geçerli koordinat giriniz (X: 60-119.5, Y: 0-80).</p>';
    return;
  }

  // Kale merkezi: (120, 40)
  let dx = 120 - xDeger;
  let dy = Math.abs(40 - yDeger);

  // Öklid mesafesi
  let mesafe = Math.sqrt(Math.pow(dx, 2) + Math.pow(dy, 2));

  // İki kale direği (y1 = 36, y2 = 44) arası açı
  let aciRadyan = Math.atan2(8 * dx, Math.pow(dx, 2) + Math.pow(dy, 2) - 16);
  let aciDerece = (aciRadyan * 180) / Math.PI;
  if (aciDerece < 0) {
    aciDerece = 0;
  }

  // Lojistik regresyon olasılık tahmini
  let xg;
  if (vurus === 'penalti') {
    xg = 0.76;
  } else {
    let z = -1.35 - 0.115 * mesafe + 0.048 * aciDerece;
    if (vurus === 'kafa') {
      z = z - 0.75;
    }
    xg = 1 / (1 + Math.exp(-z));
  }

  let yorum;
  if (xg >= 0.40) {
    yorum = 'Çok yüksek gol fırsatı';
  } else if (xg >= 0.18) {
    yorum = 'Orta düzeyde gol fırsatı';
  } else {
    yorum = 'Düşük gol olasılığı';
  }

  let yuzde = (xg * 100).toFixed(1);
  sonucKutusu.innerHTML =
    '<p><strong>Kale Mesafesi (d):</strong> ' + mesafe.toFixed(2) + ' birim</p>' +
    '<p><strong>Kaleyi Gören Açı:</strong> ' + aciDerece.toFixed(1) + ' derece</p>' +
    '<p><strong>Tahmini xG:</strong> ' + xg.toFixed(2) + ' (%' + yuzde + ')</p>' +
    '<p><strong>Değerlendirme:</strong> ' + yorum + '</p>';
}

// 2. Pozisyon Rolü Açıklama Fonksiyonu (switch-case)
function rolGoster() {
  let secim = document.getElementById('rolSecimi').value;
  let detayAlani = document.getElementById('rolDetay');
  let baslik = '';
  let aciklama = '';
  let olcutler = '';

  switch (secim) {
    case 'GK':
      baslik = 'Kaleci (GK) - Süpürücü ve İlk Oyun Kurucu';
      aciklama = 'Geleneksel refleks kaleciliğinin ötesinde geriden oyun başlatan modern rol.';
      olcutler = 'Ayak Kullanımı, PSxG, Süpürücü Kaleci Aksiyonları';
      break;
    case 'CB':
      baslik = 'Stoper (CB) - Oyun Kurucu ve Savunmacı';
      aciklama = 'Geriden oyun kurma ve savunma hattını yönetme sorumluluğu.';
      olcutler = 'İlerletici Pas, Hava Topu, Rest Defense';
      break;
    case 'FB':
      baslik = 'Bek / Kanat Bek (FB) - Koridor Dinamosu';
      aciklama = 'Kenar koridorlarını savunmada ve hücumda kullanan dinamik oyuncu.';
      olcutler = 'İnverted Koşular, xA Üretimi, 1v1 Savunma';
      break;
    case 'DM':
      baslik = 'Defansif Orta Saha (DM) - 6 Numara';
      aciklama = 'Oyun temposunun kontrolü ve rakip baskısına karşı direnç merkezi.';
      olcutler = 'Pres Direnci, Top Kazanma, Half-Space Kapama';
      break;
    case 'CM':
      baslik = 'Merkez Orta Saha (CM) - 8 Numara';
      aciklama = 'İki ceza sahası arasında bağlantı kuran ve top taşıyan oyuncu.';
      olcutler = 'İlerletici Taşıma, Ön Pres, Bağlantı Pasları';
      break;
    case 'AM':
      baslik = 'Ofansif Orta Saha (AM) - 10 Numara';
      aciklama = 'Ceza sahası önü hakimiyeti ve son pas üretimiyle öne çıkan rol.';
      olcutler = 'Half-Space Kullanımı, Kilit Pas, Skor Tehdidi';
      break;
    case 'WG':
      baslik = 'Kanat Forvet (WG) - Skor ve İzolasyon';
      aciklama = 'Birebirde etkili, içe kat eden kenar hücum oyuncusu.';
      olcutler = '1v1 Dribling, İç Koridor Koşuları, xG Üretimi';
      break;
    case 'ST':
      baslik = 'Santrafor (ST) - 9 Numara';
      aciklama = 'İlk baskı hattını kuran ve ceza sahasında bitiricilik sağlayan oyuncu.';
      olcutler = 'Bağlantı Oyunu, xG Verimliliği, Kör Nokta Koşuları';
      break;
  }

  detayAlani.innerHTML =
    '<p><strong>' + baslik + '</strong></p>' +
    '<p>' + aciklama + '</p>' +
    '<p><strong>Temel Ölçütler:</strong> ' + olcutler + '</p>';
}

// 3. Turnuva Tablosu Filtreleme Fonksiyonu
function turnuvaFiltrele() {
  let secilen = document.getElementById('turnuvaFiltre').value;
  let satirlar = document.querySelectorAll('#turnuvaTablosu tbody tr');

  for (let i = 0; i < satirlar.length; i++) {
    let grup = satirlar[i].getAttribute('data-grup');
    if (secilen === 'tumu' || grup === secilen) {
      satirlar[i].style.display = '';
    } else {
      satirlar[i].style.display = 'none';
    }
  }
}

// 4. İletişim Formu Kontrol Fonksiyonu
function formuKontrolEt(event) {
  event.preventDefault();

  let ad = document.getElementById('adSoyad').value.trim();
  let eposta = document.getElementById('eposta').value.trim();
  let konu = document.getElementById('konu').value;
  let mesaj = document.getElementById('mesaj').value.trim();
  let sonuc = document.getElementById('formSonuc');

  if (ad.length < 3) {
    sonuc.className = 'form-bilgi hata';
    sonuc.textContent = 'Lütfen en az 3 karakterli ad soyad giriniz.';
    return false;
  }

  if (eposta.indexOf('@') === -1 || eposta.indexOf('.') === -1) {
    sonuc.className = 'form-bilgi hata';
    sonuc.textContent = 'Lütfen geçerli bir e-posta adresi giriniz.';
    return false;
  }

  if (konu === '') {
    sonuc.className = 'form-bilgi hata';
    sonuc.textContent = 'Lütfen bir konu seçiniz.';
    return false;
  }

  if (mesaj.length < 10) {
    sonuc.className = 'form-bilgi hata';
    sonuc.textContent = 'Mesajınız en az 10 karakter olmalıdır.';
    return false;
  }

  sonuc.className = 'form-bilgi basarili';
  sonuc.textContent = 'Teşekkürler ' + ad + ', mesajınız doğrulandı.';
  document.getElementById('iletisimFormu').reset();
  return true;
}
