# Gerçek Domain Bağlama & Yayınlama Rehberi (GitHub Pages)

Bu klasördeki (`docs/`) site, **GitHub Pages** üzerinden **ücretsiz hosting + ücretsiz HTTPS (SSL)** ile yayına hazır hale getirilmiştir. Tek yapmanız gereken adımlar aşağıdadır.

---

## Adım 1: GitHub Pages'i Aktif Etme (Ücretsiz Canlı Önizleme)

1. GitHub'da deponuzu açın: `https://github.com/Tarkancy/Futbol_Veri_Analizi`
2. Üst menüden **Settings** → sol menüden **Pages** bölümüne girin.
3. **Build and deployment → Source** seçeneğini **Deploy from a branch** yapın.
4. **Branch** kısmından: `main` ve klasör olarak `/docs` seçip **Save** butonuna basın.
5. 1–2 dakika içinde siteniz ücretsiz adreste açılacaktır:
   `https://tarkancy.github.io/Futbol_Veri_Analizi/`

---

## Adım 2: Domain Satın Alma (Sizin Yapacağınız Kısım)

Aşağıdaki kayıt firmalarından herhangi birinden bütçenize uygun bir domain alabilirsiniz (örn. `.com`, `.com.tr`, `.dev`, `.xyz`):
- **Turhost / Natro / İsimtescil / Metunic** (Türkiye içi `.com.tr` ve `.com` için uygun)
- **Cloudflare Registrar / Namecheap / Porkbun** (Global fiyatlar ve ücretsiz gizlilik)

---

## Adım 3: Domain DNS Kayıtlarını GitHub Pages'e Yönlendirme

Domain aldığınız firmanın **DNS Yönetimi** paneline girip aşağıdaki kayıtları ekleyin:

### 1) Kök Domain (`alanadiniz.com`) için 4 adet `A` Kaydı:
| Tür (Type) | Host / Ad | Değer (IP Adresi) | TTL |
|---|---|---|---|
| `A` | `@` | `185.199.108.153` | Otomatik / 3600 |
| `A` | `@` | `185.199.109.153` | Otomatik / 3600 |
| `A` | `@` | `185.199.110.153` | Otomatik / 3600 |
| `A` | `@` | `185.199.111.153` | Otomatik / 3600 |

### 2) `www` Alt Alan Adı (`www.alanadiniz.com`) için `CNAME` Kaydı:
| Tür (Type) | Host / Ad | Değer (Hedef) | TTL |
|---|---|---|---|
| `CNAME` | `www` | `tarkancy.github.io` | Otomatik / 3600 |

---

## Adım 4: GitHub'da Özel Domaini Tanımlama ve HTTPS Açma

1. Tekrar GitHub → **Settings → Pages** sayfasına gidin.
2. **Custom domain** kutusuna satın aldığınız domaini yazın (örn. `alanadiniz.com`) ve **Save** deyin.
   *(GitHub otomatik olarak `docs/CNAME` dosyasını oluşturacaktır; isterseniz `docs/CNAME.example` dosyasını `CNAME` olarak yeniden adlandırıp içine domaininizi kendiniz de yazabilirsiniz.)*
3. DNS doğrulaması tamamlandıktan sonra (genellikle 5–30 dakika) **Enforce HTTPS** kutusunu işaretleyin.
4. İsteğe bağlı olarak `docs/index.html` (`og:url`), `docs/robots.txt` ve `docs/sitemap.xml` içindeki URL'yi kendi domaininizle güncelleyin.
