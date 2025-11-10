# -*- mode: python ; coding: utf-8 -*-

# --- AJOUTS IMPORTANTS POUR KIVY ---
from kivy_deps import sdl2, glew
# ------------------------------------

block_cipher = None

a = Analysis(
    ['JessnaDownload.py'],
    pathex=[],
    binaries=[],
    # --- AJOUT DU LOGO ET DES COOKIES ---
    # On dit à PyInstaller d'inclure ces fichiers dans le dossier final.
    datas=[
        ('logo_jessna.png', '.'),
        ('cookies.txt', '.')
    ],
    # ------------------------------------
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='JessnaDownloader',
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
    # --- AJOUT DE L'ICONE DE L'APPLICATION ---
    icon='logo_jessna.ico'
    # -----------------------------------------
)

# --- AJOUTS IMPORTANTS POUR KIVY ---
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    *[Tree(p) for p in (sdl2.dep_bins + glew.dep_bins)],
    strip=False,
    upx=True,
    upx_exclude=[],
    name='JessnaDownloader',
)
# ------------------------------------