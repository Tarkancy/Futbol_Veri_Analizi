/* ==========================================================================
   FC StreamAnalytics Pro — İnteraktif JavaScript (Vanilla JS)
   İçerik:
   1. Tema Değiştirici (localStorage) & Mobil Menü
   2. Canlı Saha Üzerinde xG (Beklenen Gol) Simülatörü (HTML5 Canvas)
   3. Uygulama Modülleri Sekme Sistemi
   4. 8 Modern Pozisyon Rolü Keşfedici
   5. Python Kod Örnekleri & Kopyalama Özelliği
   6. Turnuva Filtreleme Kartları
   7. İletişim Formu İstemci Tarafı Doğrulama (Validation)
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
  initThemeToggle();
  initMobileMenu();
  initBackToTop();
  initActiveNavHighlight();
  initXgSimulator();
  initModuleTabs();
  initPositionRoles();
  initCodeShowcase();
  initTournaments();
  initContactForm();

  const yearEl = document.getElementById('currentYear');
  if (yearEl) {
    yearEl.textContent = new Date().getFullYear();
  }
});

/* --------------------------------------------------------------------------
   1. AÇIK / KOYU TEMA VE MOBİL MENÜ
   -------------------------------------------------------------------------- */
function initThemeToggle() {
  const html = document.documentElement;
  const toggleBtn = document.getElementById('themeToggle');
  const themeIcon = document.getElementById('themeIcon');

  const savedTheme = localStorage.getItem('fc_theme') || 'dark';
  applyTheme(savedTheme);

  toggleBtn.addEventListener('click', () => {
    const nextTheme = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    applyTheme(nextTheme);
    localStorage.setItem('fc_theme', nextTheme);
  });

  function applyTheme(theme) {
    html.setAttribute('data-theme', theme);
    themeIcon.textContent = theme === 'dark' ? '☀️' : '🌙';
  }
}

function initMobileMenu() {
  const menuToggle = document.getElementById('menuToggle');
  const mainNav = document.getElementById('mainNav');
  const navLinks = mainNav.querySelectorAll('.nav-link');

  menuToggle.addEventListener('click', () => {
    const isOpen = mainNav.classList.toggle('open');
    menuToggle.setAttribute('aria-expanded', String(isOpen));
  });

  navLinks.forEach((link) => {
    link.addEventListener('click', () => {
      mainNav.classList.remove('open');
      menuToggle.setAttribute('aria-expanded', 'false');
    });
  });
}

function initBackToTop() {
  const backBtn = document.getElementById('backToTop');
  window.addEventListener('scroll', () => {
    backBtn.classList.toggle('visible', window.scrollY > 400);
  });

  backBtn.addEventListener('click', () => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });
}

function initActiveNavHighlight() {
  const navLinks = document.querySelectorAll('.main-nav .nav-link');
  const sections = Array.from(navLinks)
    .map((link) => document.querySelector(link.getAttribute('href')))
    .filter(Boolean);

  function updateActiveLink() {
    const scrollPos = window.scrollY + 120;
    let currentId = '';

    sections.forEach((section) => {
      if (section.offsetTop <= scrollPos) {
        currentId = section.id;
      }
    });

    navLinks.forEach((link) => {
      link.classList.toggle('active', link.getAttribute('href') === `#${currentId}`);
    });
  }

  window.addEventListener('scroll', updateActiveLink, { passive: true });
  updateActiveLink();
}

/* --------------------------------------------------------------------------
   2. CANLI xG SİMÜLATÖRÜ (STATSBOMB 120x80 SAHA + LOJİSTİK REGRESYON)
   -------------------------------------------------------------------------- */
function initXgSimulator() {
  const canvas = document.getElementById('pitchCanvas');
  const ctx = canvas.getContext('2d');

  const bodyPartSelect = document.getElementById('bodyPartSelect');
  const playTypeSelect = document.getElementById('playTypeSelect');
  const clearShotsBtn = document.getElementById('clearShotsBtn');
  const presetBtns = document.querySelectorAll('.chip-btn');

  const xgValueEl = document.getElementById('xgValue');
  const xgPercentEl = document.getElementById('xgPercent');
  const xgBarEl = document.getElementById('xgBar');
  const xgQualityEl = document.getElementById('xgQuality');
  const distValueEl = document.getElementById('distValue');
  const angleValueEl = document.getElementById('angleValue');
  const coordValueEl = document.getElementById('coordValue');
  const historyListEl = document.getElementById('shotHistoryList');
  const totalXgEl = document.getElementById('totalXgValue');

  // StatsBomb hücum yarı sahası: x ∈ [60, 120], y ∈ [0, 80]
  // Canvas üzerinde kale üstte (dikey hücum görünümü)
  const pad = { top: 28, right: 24, bottom: 24, left: 24 };
  const pitchW = canvas.width - pad.left - pad.right;
  const pitchH = canvas.height - pad.top - pad.bottom;

  let currentShot = { x: 108, y: 40 };
  let shotHistory = [];

  // StatsBomb (x, y) -> Canvas (px, py) dönüşümü
  function sbToCanvas(sbX, sbY) {
    const px = pad.left + (sbY / 80) * pitchW;
    const py = pad.top + ((120 - sbX) / 60) * pitchH;
    return { px, py };
  }

  // Canvas (px, py) -> StatsBomb (x, y) dönüşümü
  function canvasToSb(px, py) {
    const clampedX = Math.max(pad.left, Math.min(pad.left + pitchW, px));
    const clampedY = Math.max(pad.top + 4, Math.min(pad.top + pitchH, py));
    const sbY = ((clampedX - pad.left) / pitchW) * 80;
    const sbX = 120 - ((clampedY - pad.top) / pitchH) * 60;
    return {
      x: Math.min(119.5, Math.max(60, sbX)),
      y: Math.min(79.5, Math.max(0.5, sbY)),
    };
  }

  // feature_engineering.py içindeki gerçek geometrik formüller + sigmoid xG modeli
  function calculateXg(sbX, sbY, bodyPart, playType) {
    const dx = 120 - sbX;
    const dy = Math.abs(40 - sbY);

    // 1) Öklid mesafesi
    const distance = Math.sqrt(dx * dx + dy * dy);

    // 2) Kaleyi gören açı (direkler y1=36, y2=44)
    const angleRad = Math.atan2(8 * dx, dx * dx + dy * dy - 16);
    const angleDeg = Math.max(0, (angleRad * 180) / Math.PI);

    // 3) Penaltı ise sabit tarihsel xG (~0.76)
    let xg;
    if (playType === 'penalty') {
      xg = 0.76;
    } else {
      // Lojistik Regresyon doğrusal kombinasyonu (z = b0 + b1*d + b2*theta + bonuslar)
      let z = -1.35 - 0.115 * distance + 0.048 * angleDeg;
      if (bodyPart === 'head') z -= 0.75;
      if (playType === 'freekick') z -= 0.45;
      xg = 1 / (1 + Math.exp(-z));
      xg = Math.min(0.96, Math.max(0.01, xg));
    }

    return { distance, angleDeg, xg };
  }

  // Saha çizimi
  function drawPitch() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Çim şeritleri
    const stripeCount = 8;
    const stripeH = pitchH / stripeCount;
    for (let i = 0; i < stripeCount; i++) {
      ctx.fillStyle = i % 2 === 0 ? '#0d3122' : '#0f3827';
      ctx.fillRect(pad.left, pad.top + i * stripeH, pitchW, stripeH);
    }

    ctx.strokeStyle = 'rgba(226, 232, 240, 0.75)';
    ctx.lineWidth = 2;

    // Dış saha çerçevesi (hücum yarı sahası)
    ctx.strokeRect(pad.left, pad.top, pitchW, pitchH);

    // Ceza sahası (x: 102..120, y: 18..62)
    const boxTL = sbToCanvas(120, 18);
    const boxBR = sbToCanvas(102, 62);
    ctx.strokeRect(boxTL.px, boxTL.py, boxBR.px - boxTL.px, boxBR.py - boxTL.py);

    // Altıpas (x: 114..120, y: 30..50)
    const sixTL = sbToCanvas(120, 30);
    const sixBR = sbToCanvas(114, 50);
    ctx.strokeRect(sixTL.px, sixTL.py, sixBR.px - sixTL.px, sixBR.py - sixTL.py);

    // Kale (y: 36..44)
    const postL = sbToCanvas(120, 36);
    const postR = sbToCanvas(120, 44);
    ctx.fillStyle = 'rgba(255, 255, 255, 0.14)';
    ctx.fillRect(postL.px, pad.top - 12, postR.px - postL.px, 12);
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 3;
    ctx.strokeRect(postL.px, pad.top - 12, postR.px - postL.px, 12);

    // Penaltı noktası (108, 40)
    const pen = sbToCanvas(108, 40);
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.arc(pen.px, pen.py, 3.5, 0, Math.PI * 2);
    ctx.fill();

    // Ceza yayı
    ctx.strokeStyle = 'rgba(226, 232, 240, 0.75)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(pen.px, pen.py, (10 / 80) * pitchW, 0.22 * Math.PI, 0.78 * Math.PI);
    ctx.stroke();

    // Geçmiş şut noktaları
    shotHistory.forEach((shot) => {
      const p = sbToCanvas(shot.x, shot.y);
      ctx.beginPath();
      ctx.arc(p.px, p.py, 5 + shot.xg * 10, 0, Math.PI * 2);
      ctx.fillStyle = shot.xg >= 0.3 ? 'rgba(34, 197, 94, 0.35)' : 'rgba(59, 130, 246, 0.35)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.5)';
      ctx.lineWidth = 1.2;
      ctx.stroke();
    });

    // Aktif şut noktası ve kale direklerine görüş açısı üçgeni
    const activeP = sbToCanvas(currentShot.x, currentShot.y);
    ctx.beginPath();
    ctx.moveTo(activeP.px, activeP.py);
    ctx.lineTo(postL.px, postL.py);
    ctx.lineTo(postR.px, postR.py);
    ctx.closePath();
    ctx.fillStyle = 'rgba(59, 130, 246, 0.22)';
    ctx.fill();
    ctx.strokeStyle = '#60a5fa';
    ctx.lineWidth = 1.6;
    ctx.setLineDash([5, 4]);
    ctx.stroke();
    ctx.setLineDash([]);

    // Aktif şut noktası işaretçisi
    const result = calculateXg(
      currentShot.x,
      currentShot.y,
      bodyPartSelect.value,
      playTypeSelect.value
    );
    const radius = 8 + result.xg * 12;

    ctx.beginPath();
    ctx.arc(activeP.px, activeP.py, radius, 0, Math.PI * 2);
    ctx.fillStyle = result.xg >= 0.35 ? '#22c55e' : result.xg >= 0.15 ? '#f59e0b' : '#ef4444';
    ctx.fill();
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 2.5;
    ctx.stroke();
  }

  function updateUI(recordShot = false) {
    const bodyPart = bodyPartSelect.value;
    const playType = playTypeSelect.value;
    const { distance, angleDeg, xg } = calculateXg(
      currentShot.x,
      currentShot.y,
      bodyPart,
      playType
    );

    xgValueEl.textContent = xg.toFixed(2);
    xgPercentEl.textContent = `(%${(xg * 100).toFixed(1)} gol ihtimali)`;
    xgBarEl.style.width = `${Math.round(xg * 100)}%`;
    distValueEl.textContent = `${distance.toFixed(1)} br`;
    angleValueEl.textContent = `${angleDeg.toFixed(1)}°`;
    coordValueEl.textContent = `(${currentShot.x.toFixed(0)}, ${currentShot.y.toFixed(0)})`;

    if (xg >= 0.4) {
      xgQualityEl.textContent = 'Çok Yüksek Fırsat';
      xgQualityEl.style.color = '#22c55e';
    } else if (xg >= 0.18) {
      xgQualityEl.textContent = 'İyi Gol Fırsatı';
      xgQualityEl.style.color = '#f59e0b';
    } else {
      xgQualityEl.textContent = 'Düşük Olasılık';
      xgQualityEl.style.color = '#ef4444';
    }

    if (recordShot) {
      shotHistory.unshift({
        x: currentShot.x,
        y: currentShot.y,
        xg,
        distance,
      });
      if (shotHistory.length > 8) shotHistory.pop();
      renderHistory();
    }

    drawPitch();
  }

  function renderHistory() {
    if (shotHistory.length === 0) {
      historyListEl.innerHTML =
        '<li class="empty-history">Saha üzerine tıklayarak kendi şut haritanızı oluşturun.</li>';
      totalXgEl.textContent = '0.00';
      return;
    }

    const total = shotHistory.reduce((sum, item) => sum + item.xg, 0);
    totalXgEl.textContent = total.toFixed(2);

    historyListEl.innerHTML = shotHistory
      .map(
        (s, idx) => `
        <li>
          <span>#${shotHistory.length - idx} · (${s.x.toFixed(0)}, ${s.y.toFixed(0)}) · ${s.distance.toFixed(1)} br</span>
          <strong>${s.xg.toFixed(2)} xG</strong>
        </li>`
      )
      .join('');
  }

  // Canvas tıklama olayı
  canvas.addEventListener('click', (event) => {
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    const px = (event.clientX - rect.left) * scaleX;
    const py = (event.clientY - rect.top) * scaleY;

    currentShot = canvasToSb(px, py);
    if (playTypeSelect.value === 'penalty') {
      playTypeSelect.value = 'open';
    }
    updateUI(true);
  });

  // Hazır senaryo butonları
  presetBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      currentShot = {
        x: Number(btn.dataset.x),
        y: Number(btn.dataset.y),
      };
      playTypeSelect.value = btn.dataset.play;
      updateUI(true);
    });
  });

  bodyPartSelect.addEventListener('change', () => updateUI(false));
  playTypeSelect.addEventListener('change', () => updateUI(false));

  clearShotsBtn.addEventListener('click', () => {
    shotHistory = [];
    renderHistory();
    drawPitch();
  });

  // İlk çizim
  updateUI(false);
}

/* --------------------------------------------------------------------------
   3. UYGULAMA MODÜLLERİ SEKME SİSTEMİ
   -------------------------------------------------------------------------- */
function initModuleTabs() {
  const modules = {
    dashboard: {
      title: 'Turnuva Dashboard (Ana Sayfa)',
      summary:
        'Seçilen uluslararası turnuvanın genel fotoğrafını tek ekranda sunar. Toplam gol, toplam xG, toplam asist ve analiz edilebilir oyuncu havuzunu hesaplar.',
      bullets: [
        'Turnuva puanı (Rating), Gol ve Kilit Pas lider tabloları',
        'Plotly ile interaktif en yüksek turnuva puanı grafikleri',
        'Takım başına maç başı xG karşılaştırma bar grafiği',
        'Tek tıkla hızlı takım oyun profili inceleme',
      ],
    },
    match: {
      title: 'Tek Maç Analizi & Şut Haritası',
      summary:
        'Seçilen herhangi bir maçın tüm olay (event) verilerini işleyerek skorun ötesindeki maç hikayesini ve taktiksel üstünlüğü ortaya çıkarır.',
      bullets: [
        'xG değerine göre ölçeklenmiş saha üzeri Şut Haritası',
        'Dakika bazlı maç zaman çizelgesi (Timeline) ve maç özeti',
        'Takım bazlı Pas Ağı (Pass Network) görselleştirmesi',
        'PPDA (Rakip Pas / Savunma Aksiyonu) pres yoğunluğu hesabı',
      ],
    },
    players: {
      title: 'Oyuncu Analizi & Cosine Similarity Scouting Motoru',
      summary:
        'Oyuncuları pozisyon rollerine göre değerlendirir, radar grafikleri üretir ve bir oyuncuya istatistiksel olarak en benzer futbolcuları bulur.',
      bullets: [
        'Cosine Similarity tabanlı Benzer Oyuncu Bulucu',
        'Çok eksenli Oyuncu Profil Radarı ve birebir karşılaştırma',
        'İndirilebilir özel HTML Scouting Raporu üretimi',
        'Performans tabanlı tahmini piyasa değeri hesaplama modeli',
      ],
    },
    tactics: {
      title: 'Taktiksel Çeyrek Analizi (FM Quadrants)',
      summary:
        'Futbol Menajerliği yaklaşımıyla oyuncuları iki eksenli dağılım grafiklerinde (çeyrek matrislerinde) konumlandırarak öne çıkan profilleri ayırır.',
      bullets: [
        'Hücum verimliliği ve bitiricilik çeyrek analizi',
        'Oyun kuruculuk ve kilit pas üretim matrisi',
        'İlerletici pas / dribling (Progressive Actions) ekseni',
        'Savunma katkısı ve top kazanma dağılımları',
      ],
    },
    teams: {
      title: 'Takım Analizi & Radar Matrisleri',
      summary:
        'Turnuvadaki tüm milli takımların hücum, oyun kuruculuk, savunma ve pres indekslerini standartlaştırarak takım profillerini kıyaslar.',
      bullets: [
        'Hücum & Oyun Kuruculuk performans matrisi',
        'Savunma & Pres direnci karşılaştırma grafikleri',
        'Takımlar arası çok boyutlu radar grafiği kıyaslaması',
        'Turnuva genelinde maç başı xG ve gol dengesi analizi',
      ],
    },
  };

  const tabBtns = document.querySelectorAll('.tab-btn');
  const panel = document.getElementById('moduleTabPanel');

  function renderModule(key) {
    const mod = modules[key];
    panel.innerHTML = `
      <div class="module-layout">
        <div>
          <h3>${mod.title}</h3>
          <p>${mod.summary}</p>
        </div>
        <div class="module-highlights">
          <h4>Öne Çıkan Çıktılar</h4>
          <ul class="check-list">
            ${mod.bullets.map((b) => `<li>${b}</li>`).join('')}
          </ul>
        </div>
      </div>
    `;
  }

  tabBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      tabBtns.forEach((b) => {
        b.classList.remove('active');
        b.setAttribute('aria-selected', 'false');
      });
      btn.classList.add('active');
      btn.setAttribute('aria-selected', 'true');
      renderModule(btn.dataset.tab);
    });
  });

  renderModule('dashboard');
}

/* --------------------------------------------------------------------------
   4. 8 MODERN POZİSYON ROLÜ (app.py -> POSITION_ROLES)
   -------------------------------------------------------------------------- */
function initPositionRoles() {
  const roles = [
    {
      code: 'GK',
      title: '🧤 Kaleci (GK) — Süpürücü & İlk Oyun Kurucu',
      desc: 'Geleneksel refleks kaleciliğinin ötesinde modern oyun kurucu.',
      pillars: ['Ayak Kullanımı', 'PSxG', 'Süpürücü Kaleci Aksiyonları'],
    },
    {
      code: 'CB',
      title: '🛡️ Stoper (CB) — Oyun Kurucu & Savunmacı',
      desc: 'Geriden oyun kurma ve hat savunma lideri.',
      pillars: ['İlerletici Pas', 'Hava Topu', 'Rest Defense'],
    },
    {
      code: 'FB',
      title: '⚡ Bek / Kanat Bek — Koridor Dinamosu',
      desc: 'Kenar koridorları domine eden dinamik rol.',
      pillars: ['İnverted Koşular', 'xA Üretimi', '1v1 Savunma'],
    },
    {
      code: 'DM',
      title: '🔒 Defansif Orta Saha (6 Numara) — Çapa',
      desc: 'Temponun kontrolü ve pres direnci.',
      pillars: ['Press Resistance', 'Top Kazanma', 'Half-Space Kapama'],
    },
    {
      code: 'CM',
      title: '⚙️ Merkez Orta Saha (8 Numara) — Motor',
      desc: 'İki ceza sahası arası mekik dokuyan güç.',
      pillars: ['Progressive Carries', 'Ön Pres', 'Bağlantı Pasları'],
    },
    {
      code: 'AM',
      title: '🎯 Ofansif Orta Saha (10 Numara) — Kilit Kırıcı',
      desc: 'Zone 14 hakimiyeti ve son pas ustası.',
      pillars: ['Half-Space', 'Kilit Pas', 'Skor Tehdidi'],
    },
    {
      code: 'WG',
      title: '⚡ Kanat Forvet — Skor & İzolasyon',
      desc: 'Birebirde etkili kenar hücumcusu.',
      pillars: ['1v1 Dribling', 'Inverted Runs', 'xG Üretimi'],
    },
    {
      code: 'ST',
      title: '⚽ Santrafor (9 Numara) — Skor & Baskı',
      desc: 'İlk pres hattı ve bitirici golcü.',
      pillars: ['Link-Up Play', 'xG Verimliliği', 'Kör Nokta Koşuları'],
    },
  ];

  const pillsEl = document.getElementById('rolePills');
  const detailEl = document.getElementById('roleDetail');

  pillsEl.innerHTML = roles
    .map(
      (r, idx) =>
        `<button type="button" class="role-btn ${idx === 0 ? 'active' : ''}" data-index="${idx}">${r.code}</button>`
    )
    .join('');

  function showRole(index) {
    const r = roles[index];
    detailEl.innerHTML = `
      <h4>${r.title}</h4>
      <p style="margin: 6px 0 0; color: var(--text-soft);">${r.desc}</p>
      <div class="role-pillars">
        ${r.pillars.map((p) => `<span class="pillar-chip">✓ ${p}</span>`).join('')}
      </div>
    `;
  }

  pillsEl.addEventListener('click', (e) => {
    const btn = e.target.closest('.role-btn');
    if (!btn) return;
    pillsEl.querySelectorAll('.role-btn').forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');
    showRole(Number(btn.dataset.index));
  });

  showRole(0);
}

/* --------------------------------------------------------------------------
   5. PYTHON KOD ÖRNEKLERİ VE KOPYALAMA BUTONU
   -------------------------------------------------------------------------- */
function initCodeShowcase() {
  const snippets = {
    feature: `import numpy as np
import pandas as pd

def extract_shot_features(events):
    """Ham olay verisinden şutları filtreler ve xG özniteliklerini türetir."""
    shots = events[events['type'] == 'Shot'].copy()
    shots['x'] = shots['location'].apply(lambda loc: loc[0])
    shots['y'] = shots['location'].apply(lambda loc: loc[1])

    # Kale Merkezine (120, 40) Öklid Mesafesi
    shots['distance'] = np.sqrt((120 - shots['x'])**2 + (40 - shots['y'])**2)

    # Kaleyi Gören Trigonometrik Açı
    dx = 120 - shots['x']
    dy = np.abs(40 - shots['y'])
    shots['angle_rad'] = np.arctan2(8 * dx, (dx**2 + dy**2 - 16))
    shots['angle_deg'] = np.degrees(shots['angle_rad'])

    # Hedef Değişken: Gol oldu mu?
    shots['is_goal'] = shots['shot_outcome'].apply(lambda x: 1 if x == 'Goal' else 0)
    return shots`,

    train: `import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

# Özellikler (Features) ve Hedef Değişken (Target)
X = df_shots[['distance', 'angle_deg']]
y = df_shots['is_goal']

# Veriyi %80 Eğitim - %20 Test Olarak Böl
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Lojistik Regresyon Modelini Eğit ve Kaydet
model = LogisticRegression()
model.fit(X_train, y_train)
joblib.dump(model, 'xg_model.pkl')`,

    loader: `from statsbombpy import sb

def get_worldcup_2022_matches():
    """Katar 2022 Dünya Kupası maçlarını StatsBomb API'den çeker."""
    return sb.matches(competition_id=43, season_id=106)

def get_match_events(match_id):
    """Seçilen maçın tüm olay (pas, şut, baskı vb.) verilerini getirir."""
    return sb.events(match_id=match_id)`,
  };

  const codeDisplay = document.getElementById('codeDisplay');
  const codeTabs = document.querySelectorAll('.code-tab');
  const copyBtn = document.getElementById('copyCodeBtn');
  let activeKey = 'feature';

  function renderCode(key) {
    activeKey = key;
    codeDisplay.textContent = snippets[key];
  }

  codeTabs.forEach((tab) => {
    tab.addEventListener('click', () => {
      codeTabs.forEach((t) => t.classList.remove('active'));
      tab.classList.add('active');
      renderCode(tab.dataset.code);
    });
  });

  copyBtn.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(snippets[activeKey]);
      copyBtn.textContent = 'Kopyalandı ✓';
      setTimeout(() => {
        copyBtn.textContent = 'Kodu Kopyala';
      }, 1800);
    } catch {
      copyBtn.textContent = 'Seçip Kopyalayın';
    }
  });

  renderCode('feature');
}

/* --------------------------------------------------------------------------
   6. TURNUVA KARTLARI VE FİLTRELEME (app.py -> TOURNAMENT_INFO)
   -------------------------------------------------------------------------- */
function initTournaments() {
  const tournaments = [
    {
      group: 'worldcup',
      tag: 'FIFA WORLD CUP',
      title: 'FIFA Dünya Kupası 2022',
      host: 'Katar',
      date: '20 Kas – 18 Ara 2022',
      teams: '32 takım',
      matches: '64 maç',
      champion: 'Arjantin',
      desc: 'Katar’da düzenlenen 22. FIFA Dünya Kupası. Arjantin finalde Fransa’yı geçerek kupaya uzandı.',
    },
    {
      group: 'worldcup',
      tag: 'FIFA WORLD CUP',
      title: 'FIFA Dünya Kupası 2018',
      host: 'Rusya',
      date: '14 Haz – 15 Tem 2018',
      teams: '32 takım',
      matches: '64 maç',
      champion: 'Fransa',
      desc: 'Rusya’nın ev sahipliği yaptığı 21. FIFA Dünya Kupası. Fransa finalde Hırvatistan’ı mağlup etti.',
    },
    {
      group: 'euro',
      tag: 'UEFA EURO',
      title: 'UEFA EURO 2024',
      host: 'Almanya',
      date: '14 Haz – 14 Tem 2024',
      teams: '24 takım',
      matches: '51 maç',
      champion: 'İspanya',
      desc: 'Almanya’da düzenlenen Avrupa Şampiyonası. İspanya finalde İngiltere’yi yenerek şampiyon oldu.',
    },
    {
      group: 'euro',
      tag: 'UEFA EURO',
      title: 'UEFA EURO 2020',
      host: 'Avrupa Şehirleri',
      date: '11 Haz – 11 Tem 2021',
      teams: '24 takım',
      matches: '51 maç',
      champion: 'İtalya',
      desc: 'Avrupa’nın farklı şehirlerinde oynanan özel edisyon. İtalya finalde İngiltere’yi penaltılarla geçti.',
    },
    {
      group: 'copa',
      tag: 'COPA AMÉRICA',
      title: 'Copa América 2024',
      host: 'ABD',
      date: '20 Haz – 14 Tem 2024',
      teams: '16 takım',
      matches: '32 maç',
      champion: 'Arjantin',
      desc: 'ABD’de düzenlenen Copa América 2024. Arjantin finalde Kolombiya’yı geçerek şampiyon oldu.',
    },
    {
      group: 'copa',
      tag: 'COPA AMÉRICA',
      title: 'Copa América 2021',
      host: 'Brezilya',
      date: '13 Haz – 10 Tem 2021',
      teams: '10 takım',
      matches: '28 maç',
      champion: 'Arjantin',
      desc: 'Brezilya’da oynanan Copa América 2021. Arjantin finalde Brezilya’yı 1-0 yenerek kupayı aldı.',
    },
  ];

  const gridEl = document.getElementById('tournamentGrid');
  const filterBtns = document.querySelectorAll('.filter-btn');

  function renderCards(filter) {
    const filtered =
      filter === 'all' ? tournaments : tournaments.filter((t) => t.group === filter);

    gridEl.innerHTML = filtered
      .map(
        (t) => `
        <article class="tournament-card">
          <span class="tour-tag">${t.tag}</span>
          <h3>${t.title}</h3>
          <p style="margin:0; color:var(--text-soft); font-size:0.9rem;">${t.desc}</p>
          <div class="tour-meta">
            <span class="tour-chip">📍 ${t.host}</span>
            <span class="tour-chip">🏆 ${t.champion}</span>
            <span class="tour-chip">👥 ${t.teams}</span>
            <span class="tour-chip">⚽ ${t.matches}</span>
          </div>
        </article>`
      )
      .join('');
  }

  filterBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      filterBtns.forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      renderCards(btn.dataset.filter);
    });
  });

  renderCards('all');
}

/* --------------------------------------------------------------------------
   7. İLETİŞİM FORMU DOĞRULAMA (FORM VALIDATION)
   -------------------------------------------------------------------------- */
function initContactForm() {
  const form = document.getElementById('contactForm');
  const fullName = document.getElementById('fullName');
  const email = document.getElementById('email');
  const topic = document.getElementById('topic');
  const message = document.getElementById('message');
  const charCount = document.getElementById('charCount');
  const feedback = document.getElementById('formFeedback');

  message.addEventListener('input', () => {
    charCount.textContent = `${message.value.length} / 400`;
  });

  form.addEventListener('submit', (e) => {
    e.preventDefault();

    const validName = validateField(
      fullName,
      'fullNameError',
      fullName.value.trim().length >= 3,
      'Lütfen en az 3 karakterli ad soyad giriniz.'
    );

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    const validEmail = validateField(
      email,
      'emailError',
      emailRegex.test(email.value.trim()),
      'Lütfen geçerli bir e-posta adresi giriniz.'
    );

    const validTopic = validateField(
      topic,
      'topicError',
      topic.value !== '',
      'Lütfen bir konu seçiniz.'
    );

    const validMessage = validateField(
      message,
      'messageError',
      message.value.trim().length >= 10,
      'Mesajınız en az 10 karakter olmalıdır.'
    );

    const isValid = validName && validEmail && validTopic && validMessage;

    if (isValid) {
      feedback.className = 'form-feedback success';
      feedback.textContent = `Teşekkürler ${fullName.value.trim()}! Mesajınız başarıyla doğrulandı ve kaydedildi.`;
      form.reset();
      charCount.textContent = '0 / 400';
    } else {
      feedback.className = 'form-feedback error';
      feedback.textContent = 'Lütfen formdaki hatalı alanları kontrol ediniz.';
    }
  });

  function validateField(inputEl, errorId, condition, errorText) {
    const errEl = document.getElementById(errorId);
    if (condition) {
      inputEl.classList.remove('input-invalid');
      errEl.textContent = '';
      return true;
    }
    inputEl.classList.add('input-invalid');
    errEl.textContent = errorText;
    return false;
  }
}
