"""Core functions for applying compact FF8 diagnostic sector patches."""
from __future__ import annotations

import hashlib
import json
import os
import struct
import zlib
from pathlib import Path
from typing import Callable, Optional

MAGIC = b"FF8DLT1\0"
CHUNK_SIZE = 8 * 1024 * 1024


class PatchError(Exception):
    """Raised when a source image or delta patch fails validation."""


def sha256_file(path: Path, progress: Optional[Callable[[int, int], None]] = None,
                cancel_check: Optional[Callable[[], bool]] = None) -> str:
    digest = hashlib.sha256()
    total = path.stat().st_size
    done = 0
    with path.open("rb") as stream:
        while True:
            if cancel_check and cancel_check():
                raise PatchError("Operation cancelled.")
            block = stream.read(CHUNK_SIZE)
            if not block:
                break
            digest.update(block)
            done += len(block)
            if progress:
                progress(done, total)
    return digest.hexdigest()


def load_delta(patch_path: Path) -> tuple[dict, bytes]:
    try:
        blob = patch_path.read_bytes()
    except OSError as exc:
        raise PatchError(f"Cannot read patch file:\n{exc}") from exc
    if len(blob) < 12 or blob[:8] != MAGIC:
        raise PatchError("This is not a supported FF8DLT1 patch file.")
    metadata_length = struct.unpack_from("<I", blob, 8)[0]
    payload_start = 12 + metadata_length
    if metadata_length <= 0 or payload_start > len(blob):
        raise PatchError("The patch header is damaged or incomplete.")
    try:
        metadata = json.loads(blob[12:payload_start].decode("utf-8"))
        payload = zlib.decompress(blob[payload_start:])
    except (UnicodeDecodeError, json.JSONDecodeError, zlib.error) as exc:
        raise PatchError(f"The patch data could not be decoded:\n{exc}") from exc
    if metadata.get("format") != "FF8DLT1":
        raise PatchError("Unsupported patch format version.")
    sector_size = metadata.get("sector_size")
    count = metadata.get("changed_sector_count")
    if not isinstance(sector_size, int) or sector_size <= 0:
        raise PatchError("Invalid sector size in patch metadata.")
    if not isinstance(count, int) or count < 0:
        raise PatchError("Invalid changed-sector count in patch metadata.")
    expected_payload_size = count * (4 + sector_size)
    if len(payload) != expected_payload_size:
        raise PatchError("Patch sector data length does not match its header.")
    return metadata, payload


def cue_text(bin_path: Path) -> str:
    # CUE FILE paths are relative to the CUE's directory.
    return (
        f'FILE "{bin_path.name}" BINARY\n'
        "  TRACK 01 MODE2/2352\n"
        "    INDEX 01 00:00:00\n"
    )


def apply_delta(source_bin: Path, patch_path: Path, output_bin: Path,
                progress: Optional[Callable[[str, float, str], None]] = None,
                cancel_check: Optional[Callable[[], bool]] = None) -> dict:
    source_bin = source_bin.expanduser().resolve()
    patch_path = patch_path.expanduser().resolve()
    output_bin = output_bin.expanduser().resolve()

    if not source_bin.is_file():
        raise PatchError(f"Original BIN not found:\n{source_bin}")
    if not patch_path.is_file():
        raise PatchError(f"Diagnostic patch not found:\n{patch_path}")
    if output_bin == source_bin:
        raise PatchError("For safety, the original BIN cannot be used as the output.")
    if output_bin.exists():
        raise PatchError("The output BIN already exists. Choose a new filename.")

    metadata, payload = load_delta(patch_path)
    source_size = source_bin.stat().st_size
    if source_size != metadata.get("source_size"):
        raise PatchError(
            "The selected BIN has the wrong size for this patch.\n\n"
            f"Expected: {metadata.get('source_size'):,} bytes\n"
            f"Selected: {source_size:,} bytes"
        )
    output_size = metadata.get("output_size")
    sector_size = metadata["sector_size"]
    if output_size != source_size:
        raise PatchError("This patch expects an output image with a different size.")

    output_bin.parent.mkdir(parents=True, exist_ok=True)
    cue_path = output_bin.with_suffix(".cue")
    report_path = Path(str(output_bin) + ".report.json")
    temp_bin = output_bin.with_name(output_bin.name + ".partial")
    temp_cue = cue_path.with_name(cue_path.name + ".partial")
    temp_report = report_path.with_name(report_path.name + ".partial")
    for sidecar in (cue_path, report_path, temp_bin, temp_cue, temp_report):
        if sidecar.exists():
            raise PatchError(f"An output or temporary file already exists:\n{sidecar}")

    try:
        # Copy and hash the source in one pass. No output is published until all
        # checks, including the final output SHA-256, have passed.
        source_digest = hashlib.sha256()
        copied = 0
        with source_bin.open("rb") as src, temp_bin.open("xb") as dst:
            while True:
                if cancel_check and cancel_check():
                    raise PatchError("Operation cancelled.")
                block = src.read(CHUNK_SIZE)
                if not block:
                    break
                source_digest.update(block)
                dst.write(block)
                copied += len(block)
                if progress:
                    progress("copy", 0.45 * copied / max(source_size, 1),
                             f"Checking original BIN and copying: {copied:,} / {source_size:,} bytes")
            dst.flush()
            os.fsync(dst.fileno())

        actual_source_sha = source_digest.hexdigest()
        expected_source_sha = str(metadata.get("source_sha256", "")).lower()
        if actual_source_sha.lower() != expected_source_sha:
            raise PatchError(
                "The selected BIN is not the exact original disc image required by this patch.\n\n"
                f"Expected SHA-256:\n{expected_source_sha}\n\n"
                f"Selected SHA-256:\n{actual_source_sha}\n\n"
                "Choose the untouched original USA BIN for the selected disc, not a previously patched image."
            )

        record_size = 4 + sector_size
        previous_lba = -1
        patched = 0
        with temp_bin.open("r+b") as image:
            for index in range(metadata["changed_sector_count"]):
                if cancel_check and cancel_check():
                    raise PatchError("Operation cancelled.")
                record_offset = index * record_size
                lba = struct.unpack_from("<I", payload, record_offset)[0]
                if lba <= previous_lba:
                    raise PatchError("Patch sector addresses are not strictly increasing.")
                previous_lba = lba
                image_offset = lba * sector_size
                if image_offset + sector_size > output_size:
                    raise PatchError(f"Patch contains an out-of-range sector address: {lba}.")
                image.seek(image_offset)
                image.write(payload[record_offset + 4:record_offset + record_size])
                patched += 1
                if progress:
                    fraction = 0.45 + 0.08 * patched / max(metadata["changed_sector_count"], 1)
                    progress("patch", fraction,
                             f"Applying diagnostic sectors: {patched} / {metadata['changed_sector_count']}")
            image.flush()
            os.fsync(image.fileno())

        if temp_bin.stat().st_size != output_size:
            raise PatchError("The generated image has an unexpected file size.")

        expected_output_sha = str(metadata.get("output_sha256", "")).lower()
        if progress:
            progress("verify", 0.53, "Verifying generated BIN SHA-256…")
        actual_output_sha = sha256_file(
            temp_bin,
            progress=lambda done, total: progress(
                "verify", 0.53 + 0.45 * done / max(total, 1),
                f"Verifying generated BIN: {done:,} / {total:,} bytes"
            ) if progress else None,
            cancel_check=cancel_check,
        )
        if actual_output_sha.lower() != expected_output_sha:
            raise PatchError(
                "The generated BIN failed its expected SHA-256 check. The output was discarded.\n\n"
                f"Expected: {expected_output_sha}\nActual: {actual_output_sha}"
            )

        report = {
            "tool": "FF8 Disc 2-4 CSR Patcher",
            "format": "FF8DLT1",
            "test": metadata.get("title", patch_path.stem),
            "source_bin": str(source_bin),
            "source_size": source_size,
            "source_sha256": actual_source_sha,
            "patch_file": patch_path.name,
            "output_bin": str(output_bin),
            "output_size": output_size,
            "output_sha256": actual_output_sha,
            "changed_sector_count": metadata["changed_sector_count"],
            "sector_size": sector_size,
            "validation": {
                "source_size_matches": True,
                "source_sha256_matches": True,
                "patch_payload_structure_valid": True,
                "sector_addresses_sorted_and_in_range": True,
                "output_size_matches": True,
                "output_sha256_matches": True,
                "cue_created": True,
                "emulator_tested": False,
                "playability_certified": False,
            },
        }
        temp_cue.write_text(cue_text(output_bin), encoding="ascii", newline="\n")
        temp_report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
        os.replace(temp_bin, output_bin)
        os.replace(temp_cue, cue_path)
        os.replace(temp_report, report_path)
        if progress:
            progress("done", 1.0, "Finished. BIN, CUE and report are ready.")
        report["cue_file"] = str(cue_path)
        report["report_file"] = str(report_path)
        return report
    except Exception:
        for candidate in (temp_bin, temp_cue, temp_report):
            try:
                candidate.unlink(missing_ok=True)
            except OSError:
                pass
        raise
