// Pozisyon rolleri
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
  document.querySelectorAll('.rol-saha button').forEach(function (dugme) {
    dugme.setAttribute('aria-pressed', dugme.dataset.rol === kod);
  });
  document.getElementById('rolBaslik').textContent = ROLLER[kod][0];
  document.getElementById('rolAciklama').textContent = ROLLER[kod][1];
  document.getElementById('rolOlcut').textContent = 'Temel ölçütler: ' + ROLLER[kod][2];
}

document.querySelectorAll('.rol-saha button').forEach(function (dugme) {
  dugme.addEventListener('click', function () { rolGoster(dugme.dataset.rol); });
});

rolGoster('FB');
