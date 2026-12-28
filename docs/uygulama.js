// Bir bölümün ekran görüntüleri arasında geçiş
document.querySelectorAll('.ekranlar').forEach(function (kutu) {
  const dugmeler = kutu.querySelectorAll('.sekmeler button');
  dugmeler.forEach(function (dugme) {
    dugme.addEventListener('click', function () {
      dugmeler.forEach(function (d) {
        d.setAttribute('aria-pressed', d === dugme);
      });
      const gorsel = kutu.querySelector('img');
      gorsel.src = dugme.dataset.gorsel;
      gorsel.alt = dugme.dataset.alt;
      kutu.querySelector('.ekran-not').textContent = dugme.dataset.alt;
    });
  });
});
