// Bir bölümün ekran görüntüleri arasında geçiş
document.querySelectorAll('.ekranlar').forEach(function (kutu) {
  const dugmeler = kutu.querySelectorAll('.sekmeler button');
  const gorsel = kutu.querySelector('img');
  let istek = 0;
  dugmeler.forEach(function (dugme) {
    // Üzerine gelince önceden indir
    dugme.addEventListener('pointerenter', function () { new Image().src = dugme.dataset.gorsel; }, { once: true });
    dugme.addEventListener('click', function () {
      dugmeler.forEach(function (d) {
        d.setAttribute('aria-pressed', d === dugme);
      });
      kutu.querySelector('.ekran-not').textContent = dugme.dataset.alt;
      // Hızlı tıklamalarda yalnızca son seçilen görüntü yazılsın
      const bu = ++istek;
      const yeni = new Image();
      yeni.src = dugme.dataset.gorsel;
      gorsel.classList.add('geciyor');
      Promise.all([yeni.decode().catch(function () {}), new Promise(function (r) { setTimeout(r, 200); })]).then(function () {
        if (bu !== istek) return;
        gorsel.src = dugme.dataset.gorsel;
        gorsel.alt = dugme.dataset.alt;
        gorsel.closest('a').href = dugme.dataset.gorsel;
        gorsel.classList.remove('geciyor');
      });
    });
  });
});

// Ekran görüntüsünü büyüt
const buyuk = document.createElement('dialog');
buyuk.className = 'buyuk';
const ust = document.createElement('div');
ust.className = 'buyuk-ust';
const baslik = document.createElement('p');
baslik.id = 'buyukBaslik';
buyuk.setAttribute('aria-labelledby', 'buyukBaslik');
const kapatDugmesi = document.createElement('button');
kapatDugmesi.type = 'button';
kapatDugmesi.textContent = document.documentElement.lang === 'en' ? 'Close' : 'Kapat';
ust.append(baslik, kapatDugmesi);
const kap = document.createElement('div');
kap.className = 'buyuk-kap';
kap.tabIndex = 0;
const resim = document.createElement('img');
resim.alt = '';
kap.appendChild(resim);
buyuk.append(ust, kap);
document.body.appendChild(buyuk);
kapatDugmesi.addEventListener('click', function () { buyuk.close(); });
buyuk.addEventListener('click', function (olay) { if (olay.target === buyuk) buyuk.close(); });

document.querySelectorAll('.buyut').forEach(function (bag) {
  bag.addEventListener('click', function (olay) {
    if (olay.ctrlKey || olay.metaKey || olay.shiftKey) return;
    olay.preventDefault();
    const im = bag.querySelector('img');
    resim.width = im.width;
    resim.height = im.height;
    resim.src = bag.href;
    baslik.textContent = im.alt;
    buyuk.showModal();
    kap.scrollTo(0, 0);
  });
});
