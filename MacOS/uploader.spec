# -*- mode: python ; coding: utf-8 -*-
# PyInstaller 6+ Spec-Datei für PaperlessUploader (macOS)
# Wird von build.sh aufgerufen. Version kommt aus der Datei VERSION im Repo-Hauptordner.
import os

with open(os.path.join(SPECPATH, '..', 'VERSION'), encoding='utf-8') as _f:
    APP_VERSION = _f.read().strip()

a = Analysis(
    ['uploader.py'],
    pathex=[os.path.join(SPECPATH, '..', 'common')],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='PaperlessUploader',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    # WICHTIG: Wandelt Apple-Events (Drag & Drop auf Dock-Icon) in sys.argv um
    argv_emulation=True,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.icns',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='PaperlessUploader',
)

app = BUNDLE(
    coll,
    name='PaperlessUploader.app',
    icon='icon.icns',
    bundle_identifier='com.walfrosch92.paperlessuploader',
    info_plist={
        # Akzeptiert beliebige Dateien per Drag & Drop
        'CFBundleDocumentTypes': [
            {
                'CFBundleTypeName': 'All Documents',
                'CFBundleTypeRole': 'Viewer',
                'LSHandlerRank': 'Alternate',
                'LSItemContentTypes': ['public.item'],
            }
        ],
        'NSHighResolutionCapable': True,
        'CFBundleName': 'PaperlessUploader',
        'CFBundleDisplayName': 'PaperlessUploader',
        'CFBundleShortVersionString': APP_VERSION,
        'CFBundleVersion': APP_VERSION,
    },
)
