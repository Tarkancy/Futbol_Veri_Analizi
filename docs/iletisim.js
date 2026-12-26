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
    [ad, ad.value.trim().length < 3 ? 'Ad soyad en az 3 karakter olmalı.' : ''],
    [eposta, /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(eposta.value.trim()) ? '' : 'Geçerli bir e-posta adresi girin.'],
    [konu, konu.value === '' ? 'Bir konu seçin.' : ''],
    [mesaj, mesaj.value.trim().length < 10 ? 'Mesaj en az 10 karakter olmalı.' : '']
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
  dugme.textContent = 'Gönderiliyor…';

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
    formSonuc.textContent = 'Mesajınız gönderildi. Teşekkürler!';
    form.reset();
  } catch (hata) {
    formSonuc.className = 'form-bilgi hata';
    formSonuc.textContent = 'Mesaj gönderilemedi. Yazdıklarınız duruyor, biraz sonra yeniden deneyin.';
  }

  dugme.disabled = false;
  dugme.textContent = 'Mesajı gönder';
});

form.noValidate = true;
