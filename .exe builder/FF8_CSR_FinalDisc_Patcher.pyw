from __future__ import annotations

import hashlib
import json
import queue
import sys
import threading
import tkinter as tk
import zipfile
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from ff8_delta_core import PatchError, apply_delta, load_delta, sha256_file

APP_TITLE = "FF8 CSR 1.69a — Final-Disc Patcher v3.1 (4 Discs)"


def application_resource_dir() -> Path:
    """Return the folder containing bundled payloads/deltas in source or frozen mode."""
    bundle_dir = getattr(sys, "_MEIPASS", None)
    if bundle_dir:
        return Path(bundle_dir)
    return Path(__file__).resolve().parent


PAYLOAD_PROFILES = {
    "final_disc": {
        "filename": "FF8_CSR_1.69a_PSX_Field_Port_v1.1.0_FinalDisc.ff8psxcsr",
        "sha256": "7c15da1549ad2b97cfaa2337d27c7d950802cd948b866cd6c0e6a2cc4a44bb09",
        "version": "1.1.0",
        "label": "Reconciled final-disc payload",
        "require_no_exclusions": True,
    },
    "original_csr": {
        "filename": "FF8_CSR_1.69a_PSX_Field_Port_v1.0.1_OriginalCSR.ff8psxcsr",
        "sha256": "02a29557ffb85531b2d6fcc4c13b4f112aef9ce50cc88c77c1a011460ee35d94",
        "version": "1.0.1",
        "label": "Original CSR payload",
        "require_no_exclusions": False,
    },
}

DISC_PAYLOAD_PROFILE = {1: "final_disc", 2: "final_disc", 3: "final_disc", 4: "original_csr"}
PATCHES = {
    1: "FF8_Disc1_CSR_1.69a_FinalDisc.ff8delta",
    2: "FF8_Disc2_CSR_1.69a_FinalDisc.ff8delta",
    3: "FF8_Disc3_CSR_1.69a_FinalDisc.ff8delta",
    4: "FF8_Disc4_CSR_1.69a_OriginalCSR_IncludeHeld.ff8delta",
}
MANUAL_FIELDS = {
    1: "bggate_5.msd, bghoke_2.msd, bgmon_5.jsm, glclub1.jsm",
    2: "bchtl1a.jsm",
    3: "rgcock1.jsm, sscont1.jsm",
}

class PatcherApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("940x790")
        self.root.minsize(860, 740)
        self.events: queue.Queue = queue.Queue()
        self.worker: threading.Thread | None = None
        self.patch_dir = application_resource_dir()

        self.disc_var = tk.IntVar(value=1)
        self.source_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.info_var = tk.StringVar()
        self.package_var = tk.StringVar(value="Checking both CSR payload profiles…")
        self.status_var = tk.StringVar(value="Choose a disc, then select its untouched original USA BIN.")
        self.progress_var = tk.DoubleVar(value=0.0)

        self.payloads_verified = False
        self.payload_profiles: dict = {}

        self._style()
        self._build_ui()
        self._verify_package_on_startup()
        self._refresh_info()
        self.root.after(150, self._poll)

    def _style(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("App.TFrame", background="#f3f5f8")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Title.TLabel", background="#f3f5f8", foreground="#172033",
                        font=("Segoe UI", 18, "bold"))
        style.configure("Subtitle.TLabel", background="#f3f5f8", foreground="#5b6578",
                        font=("Segoe UI", 9))
        style.configure("CardTitle.TLabel", background="#ffffff", foreground="#172033",
                        font=("Segoe UI", 10, "bold"))
        style.configure("Body.TLabel", background="#ffffff", foreground="#344054",
                        font=("Segoe UI", 9))
        style.configure("Muted.TLabel", background="#ffffff", foreground="#667085",
                        font=("Segoe UI", 8))
        style.configure("Warning.TLabel", background="#ffffff", foreground="#9a4c10",
                        font=("Segoe UI", 9, "bold"))
        style.configure("TButton", font=("Segoe UI", 9), padding=(10, 7))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=(14, 10),
                        foreground="#ffffff", background="#2457c5")
        style.map("Accent.TButton", background=[("disabled", "#9aa8c2"),
                                                ("active", "#1946a6")])
        style.configure("TEntry", padding=7)
        style.configure("TCombobox", padding=6)
        style.configure("Horizontal.TProgressbar", troughcolor="#e6eaf0",
                        background="#2457c5")

    def _card(self, parent, title: str):
        card = ttk.Frame(parent, style="Card.TFrame", padding=13)
        card.pack(fill="x", pady=(0, 9))
        ttk.Label(card, text=title, style="CardTitle.TLabel").pack(anchor="w", pady=(0, 7))
        return card

    def _build_ui(self):
        outer = ttk.Frame(self.root, style="App.TFrame", padding=(20, 16, 20, 16))
        outer.pack(fill="both", expand=True)

        ttk.Label(outer, text="Final Fantasy VIII — CSR 1.69a Final-Disc Patcher",
                  style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            outer,
            text="Discs 1–3 use the reconciled final-disc payload with your manual changes. Disc 4 uses the original CSR payload because its supplied final image is unchanged from the original CSR build.",
            style="Subtitle.TLabel", wraplength=840
        ).pack(anchor="w", pady=(3, 13))

        disc = self._card(outer, "1. Select the disc")
        row = ttk.Frame(disc, style="Card.TFrame")
        row.pack(fill="x")
        self.disc_combo = ttk.Combobox(
            row, state="readonly", values=["Disc 1", "Disc 2", "Disc 3", "Disc 4"], width=14
        )
        self.disc_combo.current(0)
        self.disc_combo.pack(side="left")
        self.disc_combo.bind("<<ComboboxSelected>>", self._disc_changed)

        source = self._card(outer, "2. Choose the untouched original USA disc image")
        ttk.Label(
            source,
            text="The selected BIN is checked against its exact original size and SHA-256. Do not select one of the already-patched final BINs. The source file is never modified.",
            style="Body.TLabel", wraplength=830
        ).pack(anchor="w", pady=(0, 8))
        row = ttk.Frame(source, style="Card.TFrame")
        row.pack(fill="x")
        ttk.Entry(row, textvariable=self.source_var).pack(side="left", fill="x", expand=True)
        ttk.Button(row, text="Browse…", command=self._browse_source).pack(side="left", padx=(8, 0))

        payload = self._card(outer, "3. Automatically matched CSR payload profile")
        ttk.Label(payload, textvariable=self.package_var, style="Body.TLabel",
                  wraplength=830).pack(anchor="w")
        ttk.Label(payload, textvariable=self.info_var, style="Muted.TLabel",
                  wraplength=830).pack(anchor="w", pady=(7, 0))
        ttk.Label(
            payload,
            text="Discs 1–3 use v1.1.0 (no field exclusions). Disc 4 uses the original v1.0.1 payload and its original IncludeHeld delta. The GUI verifies the matching payload archive for each selected disc.",
            style="Body.TLabel", wraplength=830
        ).pack(anchor="w", pady=(7, 0))

        output = self._card(outer, "4. Save the final patched image")
        ttk.Label(
            output,
            text="Choose a new output BIN filename. A matching CUE and a JSON validation report are created beside it.",
            style="Body.TLabel", wraplength=830
        ).pack(anchor="w", pady=(0, 8))
        row = ttk.Frame(output, style="Card.TFrame")
        row.pack(fill="x")
        ttk.Entry(row, textvariable=self.output_var).pack(side="left", fill="x", expand=True)
        ttk.Button(row, text="Save as…", command=self._browse_output).pack(side="left", padx=(8, 0))

        action = self._card(outer, "5. Apply the final-disc patch and verify")
        self.apply_button = ttk.Button(
            action, text="APPLY FINAL CSR PATCH & VERIFY",
            style="Accent.TButton", command=self._start
        )
        self.apply_button.pack(fill="x")
        self.progress = ttk.Progressbar(
            action, variable=self.progress_var, maximum=100,
            mode="determinate", style="Horizontal.TProgressbar"
        )
        self.progress.pack(fill="x", pady=(11, 7))
        ttk.Label(action, textvariable=self.status_var, style="Body.TLabel",
                  wraplength=830).pack(anchor="w")

        ttk.Label(
            outer,
            text="The generated BIN is published only if its SHA-256 matches that disc's verified CSR target. The original source BIN is never modified. Structural and hash verification do not certify emulator bootability or gameplay stability.",
            style="Subtitle.TLabel", wraplength=850
        ).pack(anchor="w", pady=(2, 0))

    def _verify_one_payload_profile(self, profile_key: str) -> dict:
        spec = PAYLOAD_PROFILES[profile_key]
        package_path = self.patch_dir / spec["filename"]
        if not package_path.is_file():
            raise PatchError(f"Required CSR payload archive is missing:\n{package_path}")
        actual_sha = sha256_file(package_path)
        if actual_sha.lower() != spec["sha256"].lower():
            raise PatchError(
                f"The {spec['label']} archive failed its SHA-256 check.\n"
                f"Expected: {spec['sha256']}\nActual:   {actual_sha}"
            )
        try:
            with zipfile.ZipFile(package_path, "r") as archive:
                manifest = json.loads(archive.read("port_manifest.json").decode("utf-8"))
                if manifest.get("format") != "ff8-psx-csr-field-port":
                    raise PatchError(f"{spec['label']} has an unsupported manifest format.")
                if manifest.get("port_version") != spec["version"]:
                    raise PatchError(f"{spec['label']} has the wrong payload version.")
                payload_entries = manifest.get("payloads", [])
                if not payload_entries or manifest.get("payload_count") != len(payload_entries):
                    raise PatchError(f"{spec['label']} has an incomplete payload manifest.")
                for entry in payload_entries:
                    payload = archive.read(entry["zip_path"])
                    digest = hashlib.sha256(payload).hexdigest()
                    if len(payload) != entry["size"] or digest != entry["sha256"]:
                        raise PatchError(
                            f"CSR payload integrity check failed for {entry['zip_path']}."
                        )
        except (zipfile.BadZipFile, KeyError, json.JSONDecodeError) as exc:
            raise PatchError(f"Cannot validate {spec['label']}: {exc}") from exc

        if spec["require_no_exclusions"]:
            scope = manifest.get("scope", {})
            if (scope.get("manual_jsm_merge_exceptions") or scope.get("user_unmodified_fields")
                    or scope.get("excluded_fields")):
                raise PatchError("The reconciled v1.1.0 manifest still contains field exclusions.")
            if not all(d in manifest.get("verified_final_disc_numbers", []) for d in (1, 2, 3)):
                raise PatchError("The reconciled payload is missing final-disc verification for Discs 1–3.")

        return {"manifest": manifest, "sha256": actual_sha, "path": package_path}

    def _verify_package_on_startup(self):
        try:
            self.payload_profiles = {
                key: self._verify_one_payload_profile(key) for key in PAYLOAD_PROFILES
            }
            self.payloads_verified = True
            final_manifest = self.payload_profiles["final_disc"]["manifest"]
            original_manifest = self.payload_profiles["original_csr"]["manifest"]
            self.package_var.set(
                "Verified both payload archives: v1.1.0 reconciled final-disc payload "
                f"({final_manifest['payload_count']} variants, no exclusions) and "
                f"original CSR v1.0.1 ({original_manifest['payload_count']} variants)."
            )
        except Exception as exc:
            self.payloads_verified = False
            self.package_var.set(f"Payload verification failed: {exc}")
            self.apply_button.configure(state="disabled")

    def _payload_profile_for_disc(self, disc: int) -> tuple[str, dict]:
        key = DISC_PAYLOAD_PROFILE[disc]
        profile = self.payload_profiles.get(key)
        if not profile:
            raise PatchError(f"The required payload profile '{key}' did not pass verification.")
        return key, profile

    def _validate_delta_profile(self, metadata: dict, disc: int) -> tuple[str, dict]:
        if metadata.get("disc_number") != disc:
            raise PatchError("The selected delta is for a different disc.")
        profile_key, profile = self._payload_profile_for_disc(disc)
        if profile_key == "final_disc":
            paired_sha = metadata.get("final_disc_payload_archive_sha256")
            expected_label = "reconciled v1.1.0 final-disc payload"
        else:
            paired_sha = metadata.get("csr_source_archive_sha256")
            expected_label = "original CSR v1.0.1 payload"
        if str(paired_sha or "").lower() != profile["sha256"].lower():
            raise PatchError(f"The selected Disc {disc} delta does not match the {expected_label} archive.")
        if disc == 4 and metadata.get("held_fields_included") is not True:
            raise PatchError("Disc 4 must use the original CSR IncludeHeld delta matching the supplied final image.")
        return profile_key, profile

    def _disc_changed(self, _event=None):
        self.disc_var.set(int(self.disc_combo.get().split()[-1]))
        self._refresh_info()

    def _refresh_info(self):
        disc = self.disc_var.get()
        patch_path = self.patch_dir / PATCHES[disc]
        if not patch_path.is_file():
            self.info_var.set(f"Required Disc {disc} delta is missing: {patch_path.name}")
            self._suggest_output()
            return
        try:
            metadata, _payload = load_delta(patch_path)
            profile_key, profile = self._validate_delta_profile(metadata, disc)
            if profile_key == "final_disc":
                manual = MANUAL_FIELDS[disc]
                prefix = f"Disc {disc}: reconciled v1.1.0 payload. Manual final-image payloads: {manual}."
            else:
                held = ", ".join(metadata.get("held_fields_present_on_disc", []))
                prefix = (
                    "Disc 4: original CSR v1.0.1 payload only; IncludeHeld delta applies "
                    f"{metadata.get('csr_jsm_replacements')} JSM + {metadata.get('csr_msd_replacements')} MSD replacements. "
                    f"Held fields present and included: {held}."
                )
            self.info_var.set(
                f"{prefix} Expected final BIN SHA-256: {metadata['output_sha256']} | "
                f"{metadata['changed_sector_count']:,} sectors in the delta."
            )
        except Exception as exc:
            self.info_var.set(f"Cannot validate the selected delta/profile: {exc}")
        self._suggest_output()

    def _suggest_output(self):
        source = self.source_var.get().strip()
        if not source:
            return
        disc = self.disc_var.get()
        self.output_var.set(
            str(Path(source).parent / f"FF8_Disc{disc}_CSR_1.69a_Final.bin")
        )

    def _browse_source(self):
        disc = self.disc_var.get()
        path = filedialog.askopenfilename(
            title=f"Select untouched original USA Disc {disc} BIN",
            filetypes=[("PlayStation BIN images", "*.bin *.BIN"), ("All files", "*.*")]
        )
        if path:
            self.source_var.set(path)
            self._suggest_output()

    def _browse_output(self):
        initial = self.output_var.get().strip()
        path = filedialog.asksaveasfilename(
            title="Save final patched BIN",
            defaultextension=".bin",
            initialfile=Path(initial).name if initial else f"FF8_Disc{self.disc_var.get()}_CSR_Final.bin",
            initialdir=str(Path(initial).parent) if initial else None,
            filetypes=[("BIN image", "*.bin")]
        )
        if path:
            self.output_var.set(path)

    def _start(self):
        if self.worker and self.worker.is_alive():
            return
        if not self.payloads_verified:
            messagebox.showerror(APP_TITLE, "The required CSR payload archives did not pass verification.")
            return

        source_text = self.source_var.get().strip()
        output_text = self.output_var.get().strip()
        source = Path(source_text) if source_text else None
        output = Path(output_text) if output_text else None
        disc = self.disc_var.get()
        patch = self.patch_dir / PATCHES[disc]

        if not source or not source.is_file():
            messagebox.showwarning(APP_TITLE, "Select the untouched original USA BIN for the selected disc.")
            return
        if not output:
            messagebox.showwarning(APP_TITLE, "Choose an output BIN path.")
            return
        if output.suffix.lower() != ".bin":
            messagebox.showwarning(APP_TITLE, "The output filename must end in .bin.")
            return
        if output.resolve() == source.resolve() or output.exists():
            messagebox.showwarning(APP_TITLE, "Choose a new output path. The source and existing files will not be overwritten.")
            return
        if not patch.is_file():
            messagebox.showerror(APP_TITLE, f"The required delta is missing:\n{patch}")
            return

        try:
            metadata, _payload = load_delta(patch)
            self._validate_delta_profile(metadata, disc)
            if metadata.get("source_size") != source.stat().st_size:
                raise PatchError(
                    "The selected BIN has the wrong size for this disc.\n"
                    f"Expected: {metadata.get('source_size'):,} bytes\n"
                    f"Selected: {source.stat().st_size:,} bytes"
                )
        except Exception as exc:
            messagebox.showerror(APP_TITLE, str(exc))
            return

        self.apply_button.configure(state="disabled")
        self.progress_var.set(0)
        profile_key = DISC_PAYLOAD_PROFILE[disc]
        self.status_var.set(f"Starting Disc {disc} source identity check using the {profile_key} payload profile…")
        self.worker = threading.Thread(
            target=self._worker_apply,
            args=(source, patch, output, disc, metadata, profile_key),
            daemon=True
        )
        self.worker.start()

    def _worker_apply(self, source: Path, patch: Path, output: Path, disc: int,
                      metadata: dict, profile_key: str):
        try:
            result = apply_delta(
                source, patch, output,
                progress=lambda _stage, fraction, message:
                    self.events.put(("progress", fraction * 100.0, message))
            )
            report_path = Path(str(output) + ".report.json")
            report = json.loads(report_path.read_text(encoding="utf-8"))
            profile = self.payload_profiles[profile_key]
            profile_spec = PAYLOAD_PROFILES[profile_key]
            profile_manifest = profile["manifest"]
            report["csr_payload_profile"] = {
                "profile_key": profile_key,
                "payload_archive": profile_spec["filename"],
                "payload_archive_sha256": profile["sha256"],
                "payload_archive_version": profile_spec["version"],
                "payload_archive_manifest_payload_count": profile_manifest.get("payload_count"),
                "paired_delta_sha256": sha256_file(patch),
                "manual_final_image_payload_overrides": MANUAL_FIELDS.get(disc, []),
                "held_fields_included": bool(metadata.get("held_fields_included", False)),
                "held_fields_present_on_disc": metadata.get("held_fields_present_on_disc", []),
                "legacy_manifest_manual_jsm_merge_exceptions": (
                    profile_manifest.get("scope", {}).get("manual_jsm_merge_exceptions", [])
                    if profile_key == "original_csr" else []
                ),
            }
            report["final_disc_payload"] = {
                "payload_archive": profile_spec["filename"],
                "payload_archive_sha256": profile["sha256"],
                "payload_archive_version": profile_spec["version"],
                "disc_payload_profile": profile_key,
                "manual_field_payload_overrides": MANUAL_FIELDS.get(disc, []),
                "held_fields_included": bool(metadata.get("held_fields_included", False)),
                "held_fields_present_on_disc": metadata.get("held_fields_present_on_disc", []),
                "field_name_exclusions": [],
                "legacy_manifest_exception_metadata": (
                    profile_manifest.get("scope", {}).get("manual_jsm_merge_exceptions", [])
                    if profile_key == "original_csr" else []
                ),
                "target_final_disc_sha256": metadata["output_sha256"],
                "final_disc_source_archive": metadata.get("final_disc_image_source", "Original CSR v1.0.1 Disc 4 build"),
            }
            report["validation"]["paired_payload_archive_sha256_matches"] = True
            report["validation"]["correct_payload_profile_selected_for_disc"] = True
            report["validation"]["no_field_name_exclusions_applied"] = True
            report["validation"]["all_available_disc4_held_fields_included"] = (
                disc != 4 or len(metadata.get("held_fields_present_on_disc", [])) == 4
            )
            report["validation"]["exact_final_disc_sha256_matches"] = (
                result.get("output_sha256", "").lower() == metadata["output_sha256"].lower()
            )
            report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            self.events.put(("success", result, report_path, disc))
        except Exception as exc:
            self.events.put(("error", str(exc)))

    def _poll(self):
        try:
            while True:
                item = self.events.get_nowait()
                if item[0] == "progress":
                    _, fraction, message = item
                    self.progress_var.set(max(0.0, min(100.0, fraction)))
                    self.status_var.set(message)
                elif item[0] == "success":
                    _, result, report_path, disc = item
                    self.progress_var.set(100)
                    self.status_var.set(
                        f"Disc {disc} complete. Exact final-disc SHA-256 verified."
                    )
                    self.apply_button.configure(state="normal")
                    messagebox.showinfo(
                        APP_TITLE,
                        "Final-disc patch completed and verified.\n\n"
                        f"BIN: {result['output_bin']}\n"
                        f"CUE: {result['cue_file']}\n"
                        f"Report: {report_path}\n\n"
                        f"SHA-256: {result['output_sha256']}"
                    )
                elif item[0] == "error":
                    _, message = item
                    self.status_var.set("Patch failed. No unverified output was published.")
                    self.apply_button.configure(state="normal")
                    messagebox.showerror(APP_TITLE, message)
        except queue.Empty:
            pass
        self.root.after(150, self._poll)


def main():
    root = tk.Tk()
    PatcherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
