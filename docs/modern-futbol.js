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

const ROLES_EN = {
  GK: ['Goalkeeper: sweeper and first playmaker', 'More than a shot-stopper: the modern keeper starts the attack.', 'Footwork, PSxG, sweeping actions'],
  CB: ['Centre-back: builder and defender', 'Builds from the back and leads the defensive line.', 'Progressive passes, aerial duels, rest defence'],
  FB: ['Full-back / wing-back: engine of the flank', 'Covers the wide channel in both defence and attack.', 'Inverted runs, xA, one-on-one defending'],
  DM: ['Defensive midfielder: number 6', 'Controls the tempo and absorbs the opponent’s pressure.', 'Press resistance, ball winning, closing the half-spaces'],
  CM: ['Central midfielder: number 8', 'Links the two boxes and carries the ball forward.', 'Progressive carries, counter-pressing, link passes'],
  AM: ['Attacking midfielder: number 10', 'Owns the space in front of the box and plays the final pass.', 'Half-space play, key passes, goal threat'],
  WG: ['Winger: goals and isolation', 'A wide attacker who beats a man and cuts inside.', 'One-on-one dribbles, inside runs, xG'],
  ST: ['Striker: number 9', 'Leads the press and finishes in the box.', 'Link-up play, xG efficiency, blind-side runs']
};

const rolIngilizce = document.documentElement.lang === 'en';
const rolMetni = rolIngilizce ? ROLES_EN : ROLLER;

function rolGoster(kod) {
  document.querySelectorAll('.rol-saha button').forEach(function (dugme) {
    dugme.setAttribute('aria-pressed', dugme.dataset.rol === kod);
  });
  document.getElementById('rolBaslik').textContent = rolMetni[kod][0];
  document.getElementById('rolAciklama').textContent = rolMetni[kod][1];
  document.getElementById('rolOlcut').textContent = (rolIngilizce ? 'Key measures: ' : 'Temel ölçütler: ') + rolMetni[kod][2];
}

document.querySelectorAll('.rol-saha button').forEach(function (dugme) {
  dugme.addEventListener('click', function () { rolGoster(dugme.dataset.rol); });
});

rolGoster('FB');
