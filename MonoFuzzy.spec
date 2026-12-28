# -*- mode: python ; coding: utf-8 -*-

import sys
from pathlib import Path

python3t_dll = Path(sys.base_prefix) / "abi3t-compat" / "python3t.dll"
if not python3t_dll.is_file():
    raise FileNotFoundError(f"Python ABI compatibility DLL not found: {python3t_dll}")

a = Analysis(
    ['program.py'],
    pathex=[],
    binaries=[(str(python3t_dll), ".")],
    datas=[('localization/ru_RU.qm', 'localization')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='MonoFuzzy',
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
