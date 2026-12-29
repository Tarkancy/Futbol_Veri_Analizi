// Tek ekranlık ana sayfa: sekmeler bölümleri yan yana gezdirir, sayfa aşağı uzamaz
(function () {
  const sekmeler = Array.from(document.querySelectorAll('.ekran-sekme [role="tab"]'));
  if (!sekmeler.length) return;
  const panel = function (s) { return document.getElementById(s.getAttribute('aria-controls')); };
  let secili = 0;
  function ac(i, adres) {
    if (i === secili) return;
    const p = panel(sekmeler[i]);
    p.dataset.yon = i > secili ? 'sag' : 'sol';
    panel(sekmeler[secili]).hidden = true;
    p.hidden = false;
    secili = i;
    sekmeler.forEach(function (s, k) {
      s.setAttribute('aria-selected', k === i);
      s.tabIndex = k === i ? 0 : -1;
    });
    if (adres) { try { history.replaceState(null, '', i ? '#' + p.id : location.pathname + location.search); } catch (e) { /* önizleme çerçevesi */ } }
    scrollTo({ top: 0, behavior: 'instant' });
  }
  function adresten() {
    const i = sekmeler.findIndex(function (s) { return '#' + panel(s).id === location.hash; });
    if (i > -1) ac(i, false);
  }
  sekmeler.forEach(function (s, i) {
    s.addEventListener('click', function () { ac(i, true); });
    s.addEventListener('keydown', function (olay) {
      const n = sekmeler.length;
      const h = { ArrowRight: (i + 1) % n, ArrowLeft: (i + n - 1) % n, Home: 0, End: n - 1 }[olay.key];
      if (h === undefined) return;
      olay.preventDefault(); ac(h, true); sekmeler[h].focus();
    });
  });
  document.querySelectorAll('[data-ac]').forEach(function (b) {
    b.addEventListener('click', function (olay) {
      olay.preventDefault();
      ac(sekmeler.findIndex(function (s) { return panel(s).id === b.dataset.ac; }), true);
    });
  });
  addEventListener('hashchange', adresten);
  adresten();

  // Uygulama bölümü: soruya dokununca ekran değişir
  const sorular = document.querySelectorAll('[data-ekran]');
  sorular.forEach(function (b) {
    b.addEventListener('click', function () {
      sorular.forEach(function (o) {
        o.setAttribute('aria-pressed', o === b);
        document.getElementById(o.dataset.ekran).hidden = o !== b;
      });
    });
  });

  // Sessiz tanıtım videosu ilk kez görününce başlar, sonrası ziyaretçinin elinde
  const video = document.getElementById('tanitim');
  if (video && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const g = new IntersectionObserver(function (o) {
      if (!o[0].isIntersecting) return;
      g.disconnect();
      if (video.paused && !video.currentTime) video.play().catch(function () { /* tarayıcı izin vermezse düğme durur */ });
    }, { threshold: 0.6 });
    g.observe(video);
  }
}());
