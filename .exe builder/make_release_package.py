from __future__ import annotations

import hashlib
import sys
import zipfile
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: make_release_package.py <PyInstaller app folder>")
        return 2

    app_dir = Path(sys.argv[1]).resolve()
    exe = app_dir / "FF8_CSR_1.69a_FinalDisc_Patcher.exe"
    internal = app_dir / "_internal"

    if not exe.is_file():
        raise SystemExit(f"Missing expected EXE: {exe}")
    if not internal.is_dir():
        raise SystemExit(f"Missing PyInstaller runtime directory: {internal}")
    runtime_files = [
        "FF8_CSR_1.69a_PSX_Field_Port_v1.1.0_FinalDisc.ff8psxcsr",
        "FF8_CSR_1.69a_PSX_Field_Port_v1.0.1_OriginalCSR.ff8psxcsr",
        "FF8_Disc1_CSR_1.69a_FinalDisc.ff8delta",
        "FF8_Disc2_CSR_1.69a_FinalDisc.ff8delta",
        "FF8_Disc3_CSR_1.69a_FinalDisc.ff8delta",
        "FF8_Disc4_CSR_1.69a_OriginalCSR_IncludeHeld.ff8delta",
    ]
    missing_runtime = [name for name in runtime_files if not (internal / name).is_file()]
    if missing_runtime:
        raise SystemExit(
            "Missing patch resources in PyInstaller _internal folder: "
            + ", ".join(missing_runtime)
        )
    for required in ("README.txt", "SECURITY_AND_RELEASE_NOTES.txt"):
        if not (app_dir / required).is_file():
            raise SystemExit(f"Missing release document: {required}")

    manifest = app_dir / "SHA256SUMS.txt"
    entries = []
    for path in sorted(p for p in app_dir.rglob("*") if p.is_file()):
        if path == manifest:
            continue
        rel = path.relative_to(app_dir).as_posix()
        entries.append(f"{sha256(path)}  {rel}")

    manifest.write_text("\n".join(entries) + "\n", encoding="utf-8")

    zip_path = app_dir.parent / "FF8_CSR_Patcher_v1.0_Windows_x64.zip"
    if zip_path.exists():
        zip_path.unlink()

    with zipfile.ZipFile(
        zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
    ) as archive:
        for path in sorted(p for p in app_dir.rglob("*") if p.is_file()):
            arcname = Path(app_dir.name) / path.relative_to(app_dir)
            archive.write(path, arcname.as_posix())

    print(f"Application folder: {app_dir}")
    print(f"Checksum manifest:  {manifest}")
    print(f"Distribution ZIP:   {zip_path}")
    print(f"Files in app folder: {len(entries) + 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
