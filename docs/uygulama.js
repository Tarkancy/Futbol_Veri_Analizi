// Maç bölümündeki ekran görüntüleri arasında geçiş
const macSekmeleri = document.querySelectorAll('.sekmeler button');

macSekmeleri.forEach(function (dugme) {
  dugme.addEventListener('click', function () {
    macSekmeleri.forEach(function (d) {
      d.setAttribute('aria-pressed', d === dugme);
    });
    const gorsel = document.getElementById('macGorsel');
    gorsel.src = dugme.dataset.gorsel;
    gorsel.alt = dugme.dataset.alt;
    document.getElementById('macNot').textContent = dugme.dataset.alt + '.';
  });
});
