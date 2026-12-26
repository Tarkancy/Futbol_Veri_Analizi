// Telefon menüsü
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
