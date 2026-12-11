FINAL FANTASY VIII — CSR 1.69a FINAL-DISC PATCHER
WINDOWS DISTRIBUTION — APPLICATION VERSION 1.0
================================================

PUBLISHER METADATA
------------------
Company: FF8 Community
Product: FF8 CSR Patcher
Version: 1.0

This is a portable Windows application. Python does not need to be installed
on the end-user computer.

IMPORTANT: THIS IS A ONE-DIRECTORY APP
--------------------------------------
1. Extract the entire distribution ZIP to a normal folder.
2. Keep the EXE beside the _internal folder and all included files.
3. Double-click FF8_CSR_1.69a_FinalDisc_Patcher.exe.
4. Do NOT move the EXE out of its folder or delete the _internal folder.

PATCH PROFILE
-------------
- Discs 1–3 use the reconciled v1.1.0 payload containing the manual changes.
- Disc 4 uses the original v1.0.1 CSR payload and original IncludeHeld delta.
- The GUI automatically chooses the correct profile for the selected disc.

HOW TO USE
----------
1. Launch FF8_CSR_1.69a_FinalDisc_Patcher.exe.
2. Select Disc 1, 2, 3 or 4.
3. Select the corresponding untouched original USA BIN image.
   Do not select an already-patched BIN.
4. Choose a new output BIN filename.
5. Click APPLY FINAL CSR PATCH & VERIFY.
6. When validation succeeds, use the generated CUE file with your emulator.

OUTPUTS
-------
The patcher writes:
- A new patched BIN.
- A matching CUE file.
- A JSON validation report.

The original source BIN is never overwritten. The output is published only
when its SHA-256 matches the expected target for the selected disc.

IMPORTANT
---------
You must supply your own untouched original USA BIN for the selected disc.
The application does not include retail disc images.

The tool's structural and SHA-256 checks verify the patch result against
the configured target. They do not certify emulator bootability or gameplay
stability. Test the resulting CUE in an emulator.

SECURITY / INTEGRITY
--------------------
Compare the application files with SHA256SUMS.txt before use. The checksum
manifest detects accidental or unauthorized changes relative to the copy
from which it was generated; it does not prove who built or signed the files.

CompanyName and ProductVersion are Windows file metadata only. They are NOT
a digital signature and do not authenticate the publisher. This release is
not Authenticode-signed unless a separate signature is explicitly provided.

The previous OneFile build received heuristic detections from four VirusTotal
vendors. This release uses a OneDir layout and disables UPX; that changes the
packaging behavior but does not guarantee that any antivirus engine will
classify the new build as clean. Scan the newly built ZIP/EXE and review the
actual vendor results before public distribution.
