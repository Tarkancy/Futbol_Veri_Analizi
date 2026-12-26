// "Hangi mevkisin?" testi
const TEST_EN = document.documentElement.lang === 'en';
const m = function (tr, en) { return TEST_EN ? en : tr; };

// Her seçenek: [metin, role verdiği puanlar]
const SORULAR = [
  [m('Maçın ilk dakikasında aklından ne geçer?', 'What is on your mind in the first minute?'), [
    [m('Arkadaşlarım yerini aldı mı?', 'Is everyone in position?'), { GK: 2, CB: 2 }],
    [m('Rakip topu kimden çıkarıyor?', 'Who do they build their play through?'), { DM: 2, CM: 1, ST: 1 }],
    [m('Boş alan nerede?', 'Where is the space?'), { AM: 2, CM: 1, FB: 1 }],
    [m('Karşımdaki bek hızlı mı?', 'How quick is the full-back facing me?'), { WG: 2, FB: 1, ST: 1 }]]],
  [m('Top ayağına geldi, üstüne koşuyorlar. Ne yaparsın?', 'You have the ball and they are closing in. What do you do?'), [
    [m('En güvenli arkadaşımı bulurum', 'Find the safest teammate'), { CB: 2, GK: 1, DM: 1 }],
    [m('Vücudumla saklar, dönerim', 'Shield it and turn'), { DM: 2, CM: 2, ST: 1 }],
    [m('Çalımla geçerim', 'Take them on'), { WG: 3, FB: 1 }],
    [m('Tek dokunuşla ara pası atarım', 'Play a first-time through ball'), { AM: 3, CM: 1 }]]],
  [m('Takımın topu kaybetti. İlk hareketin?', 'Your team loses the ball. First reaction?'), [
    [m('Hemen basar, geri almaya çalışırım', 'Press at once to win it back'), { ST: 2, WG: 1, CM: 1 }],
    [m('Savunmanın önünü kapatırım', 'Screen the defence'), { DM: 3 }],
    [m('Koridoruma sprint atarım', 'Sprint back down my flank'), { FB: 3, WG: 1 }],
    [m('Bağırır, savunmayı dizerim', 'Shout and organise the back line'), { GK: 2, CB: 2 }]]],
  [m('Seni en çok ne mutlu eder?', 'What makes you happiest?'), [
    [m('Gol atmak', 'Scoring'), { ST: 3, WG: 1 }],
    [m('Golün pasını vermek', 'Setting up the goal'), { AM: 2, FB: 2 }],
    [m('Maçı gol yemeden bitirmek', 'Keeping a clean sheet'), { GK: 3, CB: 2 }],
    [m('Oyunun ritmini belirlemek', 'Setting the tempo'), { CM: 3, DM: 2 }]]],
  [m('Arkadaşların seni nasıl anlatır?', 'How would your teammates describe you?'), [
    [m('Soğukkanlı', 'Ice cold'), { GK: 2, ST: 1, CB: 1 }],
    [m('Yorulmaz', 'Tireless'), { FB: 2, CM: 2 }],
    [m('Yaratıcı', 'Creative'), { AM: 2, WG: 1 }],
    [m('Sert ama adil', 'Tough but fair'), { CB: 2, DM: 2 }]]],
  [m('Son dakika, skor eşit, korner sizin. Neredesin?', 'Last minute, level score, your corner. Where are you?'), [
    [m('Ön direkte', 'At the near post'), { ST: 2, CB: 2 }],
    [m('Topun başında', 'Taking it'), { AM: 2, FB: 1, WG: 1 }],
    [m('Ceza sahası dışında, seken topta', 'Outside the box for the loose ball'), { CM: 3, DM: 1 }],
    [m('Kontratağa karşı geride', 'Staying back against the counter'), { GK: 2, DM: 1, FB: 1 }]]],
  [m('Bir maç izlerken gözün kime takılır?', 'Who do you watch during a match?'), [
    [m('Topsuz koşu yapana', 'The one running off the ball'), { ST: 2, FB: 1 }],
    [m('Bire bir kalana', 'The one in a one-on-one'), { WG: 3 }],
    [m('Herkesten önce düşünene', 'The one thinking a step ahead'), { AM: 1, CM: 2, DM: 1 }],
    [m('Son adama', 'The last man'), { CB: 3, GK: 2 }]]]
];

const SONUCLAR = {
  GK: [m('Kaleci', 'Goalkeeper'), m('Oyunu herkesten önce görür, herkesten sonra konuşursun. Modern kaleci ilk pasın da sahibidir.', 'You see the game before anyone else. The modern goalkeeper also owns the first pass.'), 'Emiliano Martínez'],
  CB: [m('Stoper', 'Centre-back'), m('Sakinliğin takıma güven verir. Modern stoper yalnızca kesmez, atağı da başlatır.', 'Your calm settles the team. The modern centre-back starts attacks as well as stopping them.'), 'Virgil van Dijk'],
  FB: [m('Bek', 'Full-back'), m('Bir ceza sahasından ötekine koşar, ikisinde de işe yararsın. Modern bek takımın gizli oyun kurucusudur.', 'You run from box to box and matter in both. The modern full-back is a hidden playmaker.'), 'Achraf Hakimi'],
  DM: [m('6 numara', 'Number 6'), m('İşin iyi gittiğinde kimse fark etmez, sen olmayınca herkes fark eder. Dengeyi sen kurarsın.', 'Nobody notices when you play well; everyone notices when you are missing. You keep the balance.'), 'Sofyan Amrabat'],
  CM: [m('8 numara', 'Number 8'), m('Oyunun ritmi sende. Topu taşır, boşluğu doldurur, takımı birbirine bağlarsın.', 'You carry the tempo. You move the ball, fill the gaps and tie the team together.'), 'Luka Modrić'],
  AM: [m('10 numara', 'Number 10'), m('Başkasının görmediği pası görürsün. Yerin, savunma ile orta sahanın arasındaki dar alan.', 'You see the pass others miss. Your home is the tight space between midfield and defence.'), 'Antoine Griezmann'],
  WG: [m('Kanat', 'Winger'), m('Bire birden kaçmaz, onu ararsın. Çizgide başlar, ceza sahasında bitirirsin.', 'You do not avoid the one-on-one, you look for it. You start wide and finish in the box.'), 'Kylian Mbappé'],
  ST: [m('Santrafor', 'Striker'), m('Yarım boşluk sana yeter. Presi sen başlatır, işi sen bitirirsin.', 'Half a yard is enough. You start the press and you finish the job.'), 'Olivier Giroud']
};

const giris = document.getElementById('testGiris');
const soruAlani = document.getElementById('testSoru');
const sonucAlani = document.getElementById('testSonuc');
let sirasi = 0;
let puan = {};
let sonRol = 'GK';

function sahadaGoster(rol) {
  document.querySelectorAll('#testSaha [data-rol]').forEach(function (e) {
    e.classList.toggle('acik', e.dataset.rol === rol);
  });
}

function goster(alan) {
  [giris, soruAlani, sonucAlani].forEach(function (a) { a.hidden = a !== alan; });
}

function rolBul(puanlar) {
  return Object.keys(SONUCLAR).reduce(function (en, rol) {
    return (puanlar[rol] || 0) > (puanlar[en] || 0) ? rol : en;
  }, 'GK');
}

function soruGoster(odakla) {
  const soru = SORULAR[sirasi];
  document.getElementById('testSira').textContent = m('Soru ', 'Question ') + (sirasi + 1) + ' / ' + SORULAR.length;
  document.getElementById('testMetin').textContent = soru[0];
  const kutu = document.getElementById('testSecenek');
  kutu.replaceChildren();
  soru[1].forEach(function (secenek) {
    const d = document.createElement('button');
    d.type = 'button';
    d.textContent = secenek[0];
    d.addEventListener('click', function () { cevapla(secenek[1]); });
    kutu.appendChild(d);
  });
  goster(soruAlani);
  if (odakla) document.getElementById('testMetin').focus();
}

function cevapla(puanlar) {
  Object.keys(puanlar).forEach(function (rol) { puan[rol] = (puan[rol] || 0) + puanlar[rol]; });
  sirasi += 1;
  if (sirasi < SORULAR.length) {
    soruGoster(true);
  } else {
    sonucGoster(rolBul(puan));
    document.getElementById('sonucAd').focus();
  }
}

function sonucGoster(rol) {
  sonRol = rol;
  document.getElementById('sonucAd').textContent = SONUCLAR[rol][0];
  document.getElementById('sonucMetin').textContent = SONUCLAR[rol][1];
  document.getElementById('sonucOrnek').textContent = m('2022 Dünya Kupası’ndan bir örnek: ', 'An example from the 2022 World Cup: ') + SONUCLAR[rol][2];
  document.getElementById('testDurum').textContent = '';
  sahadaGoster(rol);
  goster(sonucAlani);
  history.replaceState(null, '', '?rol=' + rol);
}

function basla() {
  sirasi = 0;
  puan = {};
  sahadaGoster('');
  history.replaceState(null, '', location.pathname);
  soruGoster(true);
}

document.getElementById('testBasla').addEventListener('click', basla);
document.getElementById('testTekrar').addEventListener('click', basla);
document.getElementById('testPaylas').addEventListener('click', function () {
  const metin = m('Modern futboldaki rolüm: ', 'My role in modern football: ') + SONUCLAR[sonRol][0];
  const durum = document.getElementById('testDurum');
  if (navigator.share) {
    navigator.share({ title: metin, text: metin, url: location.href }).catch(function () {});
    return;
  }
  navigator.clipboard.writeText(metin + ' ' + location.href).then(function () {
    durum.textContent = m('Sonuç kopyalandı, istediğiniz yere yapıştırın.', 'Result copied. Paste it anywhere.');
  }, function () {
    durum.textContent = m('Bağlantıyı adres çubuğundan kopyalayın.', 'Copy the link from the address bar.');
  });
});

const paylasilan = new URLSearchParams(location.search).get('rol');
if (Object.hasOwn(SONUCLAR, paylasilan)) sonucGoster(paylasilan);
