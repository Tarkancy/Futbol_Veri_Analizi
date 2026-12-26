// Finalin üç bölümü: haritayı ve sayıları birlikte değiştirir
const FINAL_EN = document.documentElement.lang === 'en';
const finalHarita = document.getElementById('finalHarita');
const finalBilgi = document.getElementById('finalBilgi');
const finalSutlar = Array.from(finalHarita.querySelectorAll('.sut'));
const SONUC = FINAL_EN
  ? { p: 'penalty scored', g: 'goal', k: 'no goal' }
  : { p: 'penaltı golü', g: 'gol', k: 'gol değil' };
let acikEvre = '1';

function evreSec(evre) {
  acikEvre = evre;
  document.querySelectorAll('.final-bas .sekmeler button').forEach(function (d) {
    d.setAttribute('aria-pressed', d.dataset.ev === evre);
  });
  document.querySelectorAll('.evre').forEach(function (e) { e.hidden = e.dataset.ev !== evre; });
  finalSutlar.forEach(function (s) {
    s.classList.toggle('soluk', s.dataset.ev !== evre);
    s.classList.remove('secili');
  });
  finalBilgi.textContent = FINAL_EN ? 'Hover over or tap a shot.' : 'Bir şutun üzerine gelin ya da dokunun.';
}

function sutBul(olay) {
  const kutu = finalHarita.getBoundingClientRect();
  const alan = finalHarita.viewBox.baseVal;
  const px = alan.x + (olay.clientX - kutu.left) / kutu.width * alan.width;
  const py = alan.y + (olay.clientY - kutu.top) / kutu.height * alan.height;
  let secilen = null;
  let enKisa = 9;
  finalSutlar.forEach(function (s) {
    s.classList.remove('secili');
    if (s.dataset.ev !== acikEvre) return;
    const uzaklik = Math.hypot(s.dataset.x - px, s.dataset.y - py);
    if (uzaklik < enKisa) {
      enKisa = uzaklik;
      secilen = s;
    }
  });
  if (!secilen) return;
  secilen.classList.add('secili');
  const v = secilen.dataset;
  const xg = v.s === 'p' ? '' : ', xG ' + (FINAL_EN ? v.xg : v.xg.replace('.', ','));
  finalBilgi.textContent = (FINAL_EN ? v.dk + '′ ' : v.dk + '. dakika, ') + v.o + ': ' + SONUC[v.s] + xg;
}

document.querySelectorAll('.final-bas .sekmeler button').forEach(function (d) {
  d.addEventListener('click', function () { evreSec(d.dataset.ev); });
});
finalHarita.addEventListener('pointermove', sutBul);
finalHarita.addEventListener('click', sutBul);
evreSec('1');
