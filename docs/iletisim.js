function ceviri(tr, en) {
  return document.documentElement.lang === 'en' ? en : tr;
}

// İletişim formu: mesaj Web3Forms üzerinden e-postaya iletilir
const form = document.getElementById('iletisimFormu');
const formSonuc = document.getElementById('formSonuc');

function alanHatasi(alan, metin) {
  document.getElementById(alan.id + 'Hata').textContent = metin;
  if (metin) {
    alan.setAttribute('aria-invalid', 'true');
  } else {
    alan.removeAttribute('aria-invalid');
  }
  return metin !== '';
}

function formuKontrolEt() {
  const ad = document.getElementById('adSoyad');
  const eposta = document.getElementById('eposta');
  const konu = document.getElementById('konu');
  const mesaj = document.getElementById('mesaj');

  const hatalilar = [
    [ad, ad.value.trim().length < 3 ? ceviri('Ad soyad en az 3 karakter olmalı.', 'Your name needs at least 3 characters.') : ''],
    [eposta, /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(eposta.value.trim()) ? '' : ceviri('Geçerli bir e-posta adresi girin.', 'Enter a valid email address.')],
    [konu, konu.value === '' ? ceviri('Bir konu seçin.', 'Choose a topic.') : ''],
    [mesaj, mesaj.value.trim().length < 10 ? ceviri('Mesaj en az 10 karakter olmalı.', 'Your message needs at least 10 characters.') : '']
  ].filter(function (k) { return alanHatasi(k[0], k[1]); });

  if (hatalilar.length > 0) hatalilar[0][0].focus();
  return hatalilar.length === 0;
}

form.addEventListener('submit', async function (olay) {
  olay.preventDefault();
  formSonuc.textContent = '';
  if (!formuKontrolEt()) return;

  const dugme = form.querySelector('button[type="submit"]');
  dugme.disabled = true;
  dugme.textContent = ceviri('Gönderiliyor…', 'Sending…');

  try {
    const veri = Object.fromEntries(new FormData(form));
    veri.subject = 'Site mesajı: ' + veri.konu;
    const yanit = await fetch(form.action, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify(veri)
    });
    const sonuc = await yanit.json();
    if (!yanit.ok || !sonuc.success) throw new Error(sonuc.message);
    formSonuc.className = 'form-bilgi basarili';
    formSonuc.textContent = ceviri('Mesajınız gönderildi. Teşekkürler!', 'Your message has been sent. Thank you!');
    form.reset();
  } catch (hata) {
    formSonuc.className = 'form-bilgi hata';
    formSonuc.textContent = ceviri('Mesaj gönderilemedi. Yazdıklarınız duruyor, biraz sonra yeniden deneyin.', 'Your message could not be sent. Your text is still here, so please try again shortly.');
  }

  dugme.disabled = false;
  dugme.textContent = ceviri('Mesajı gönder', 'Send message');
});

form.noValidate = true;
