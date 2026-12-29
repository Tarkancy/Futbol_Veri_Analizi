// Vitrin: seçilen bölümün önizlemesini gösterir
const tahtaDugmeleri = document.querySelectorAll('.bolum-sec button');

function bolumSec(dugme) {
  tahtaDugmeleri.forEach(function (d) {
    d.setAttribute('aria-pressed', d === dugme);
  });
  const gorsel = document.getElementById('tahtaGorsel');
  gorsel.src = dugme.dataset.gorsel;
  gorsel.alt = dugme.dataset.alt;
  document.getElementById('tahtaSoru').textContent = dugme.dataset.soru;
  document.getElementById('tahtaMetin').textContent = dugme.dataset.metin;
  const bag = document.getElementById('tahtaBag');
  bag.href = 'uygulama.html#' + dugme.dataset.hedef;
  const ad = dugme.textContent.trim();
  bag.textContent = document.documentElement.lang === 'en' ? 'Explore ' + ad : ad + ' bölümünü gezin';
  document.dispatchEvent(new CustomEvent('bolumsecildi', { detail: dugme }));
}

tahtaDugmeleri.forEach(function (dugme) {
  dugme.addEventListener('click', function () { bolumSec(dugme); });
});
bolumSec(document.querySelector('.bolum-sec button[data-hedef="mac"]'));
