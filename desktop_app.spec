# -*- mode: python ; coding: utf-8 -*-
# Kullanım: python -m pip install pyinstaller, sonra python -m PyInstaller desktop_app.spec
# Sonuç dist/desktop_app klasöründedir; klasörün tamamı taşınmalıdır.
from PyInstaller.utils.hooks import collect_all, copy_metadata

# Sayfaları Streamlit dosya olarak okur, PyInstaller içe aktardıklarını göremez
datas = [('app.py', '.'), ('sayfalar', 'sayfalar'), ('veri', 'veri'), ('modeller', 'modeller'),
         ('.streamlit/config.toml', '.streamlit')]
binaries = []
hiddenimports = ['data_loader', 'feature_engineering', 'matplotlib.backends.backend_pdf',
                 *(f'futbol.{name}' for name in ('bicim', 'gezinme', 'grafik', 'izleme', 'olasilik', 'rapor',
                                                 'tablolar', 'turnuvalar', 'xg', 'xt'))]
for package in ('streamlit', 'plotly', 'statsbombpy'):
    found = collect_all(package)
    datas += found[0]
    binaries += found[1]
    hiddenimports += found[2]
datas += copy_metadata('streamlit')

a = Analysis(
    ['desktop_app.py'],
    pathex=['.'],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['sklearn', 'tkinter', 'pytest'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='desktop_app',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='desktop_app',
)
