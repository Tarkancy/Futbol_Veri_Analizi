// Komut kopyalama
document.querySelectorAll('[data-kopya]').forEach(function (d) {
  const ilk = d.textContent;
  d.addEventListener('click', function () {
    navigator.clipboard.writeText(d.dataset.kopya).then(function () {
      d.textContent = document.documentElement.lang === 'en' ? 'Copied' : 'Kopyalandı';
      setTimeout(function () { d.textContent = ilk; }, 2000);
    });
  });
});
