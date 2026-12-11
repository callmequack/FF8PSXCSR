# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller one-directory Windows build for the four-disc CSR patcher.

This intentionally uses OneDir and disables UPX. It avoids PyInstaller's
one-file self-extraction behavior and keeps runtime files visible beside the
EXE for easier inspection.
"""

from pathlib import Path

ROOT = Path(SPECPATH)

RESOURCE_FILES = [
    "FF8_CSR_1.69a_PSX_Field_Port_v1.1.0_FinalDisc.ff8psxcsr",
    "FF8_CSR_1.69a_PSX_Field_Port_v1.0.1_OriginalCSR.ff8psxcsr",
    "FF8_Disc1_CSR_1.69a_FinalDisc.ff8delta",
    "FF8_Disc2_CSR_1.69a_FinalDisc.ff8delta",
    "FF8_Disc3_CSR_1.69a_FinalDisc.ff8delta",
    "FF8_Disc4_CSR_1.69a_OriginalCSR_IncludeHeld.ff8delta",
]

missing = [name for name in RESOURCE_FILES if not (ROOT / name).is_file()]
if missing:
    raise FileNotFoundError(
        "Required patcher resources are missing: " + ", ".join(missing)
    )

VERSION_FILE = ROOT / "version_info.txt"
if not VERSION_FILE.is_file():
    raise FileNotFoundError("Required Windows version resource is missing: version_info.txt")

datas = [(str(ROOT / name), ".") for name in RESOURCE_FILES]

a = Analysis(
    [str(ROOT / "FF8_CSR_FinalDisc_Patcher.pyw")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=datas,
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
    [],
    exclude_binaries=True,
    name="FF8_CSR_1.69a_FinalDisc_Patcher",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version=str(VERSION_FILE),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="FF8_CSR_1.69a_FinalDisc_Patcher",
)
