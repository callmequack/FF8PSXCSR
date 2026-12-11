FINAL FANTASY VIII — CSR 1.69a FINAL-DISC PATCHER v3.1 (FOUR DISCS)
=======================================================================

PORTABLE WINDOWS DISTRIBUTION
-----------------------------
This build kit creates a PyInstaller OneDir Windows x64 application folder
and a ZIP distribution. End users do not need Python installed.
The EXE remains beside its _internal folder and supporting runtime files;
distribute the complete ZIP folder, not the EXE by itself.

Build instructions: BUILD_ONEDIR.txt
End-user instructions: README_FOR_USERS.txt
Application file metadata: Company FF8 Community, Version 1.0
The internal patcher logic and disc profiles remain the v3.1 four-disc release.

SECURITY-FOCUSED PACKAGING
-------------------------
The build uses OneDir mode and disables UPX. This avoids OneFile's startup
self-extraction behavior and leaves runtime files inspectable. It does not
guarantee antivirus clearance or establish publisher identity. See
SECURITY_AND_RELEASE_NOTES.txt for the previous scan observations and
recommended release checks.

PURPOSE
-------
This is the definitive four-disc patcher for the supplied final-disc set.
The GUI automatically selects the correct payload profile for each disc:

  Discs 1–3: reconciled final-disc payload v1.1.0
              Includes the manual field changes read from your final Disc 1,
              Disc 2 and Disc 3 images. No previous field-name exclusions or
              manual-merge exceptions are carried forward.

  Disc 4:     original CSR payload v1.0.1 only
              Disc 4 was not manually changed. Its supplied final BIN is an
              exact SHA-256 match for the original v2.2 Disc 4 IncludeHeld
              target. The original payload archive and its IncludeHeld delta
              are retained for Disc 4; the v1.1.0 payload is not used there.

WHAT THE GUI DOES
-----------------
- Offers Disc 1, 2, 3 and 4 in one selector.
- Automatically binds Discs 1–3 to the v1.1.0 final-disc payload archive.
- Automatically binds Disc 4 to the original v1.0.1 CSR payload archive.
- Verifies both payload archives by SHA-256 and checks every payload member
  against the archive manifest.
- Verifies that each selected disc delta references the correct payload archive.
- Checks the exact original retail BIN size and SHA-256 before patching.
- Applies a prebuilt sector delta and verifies the exact target BIN SHA-256.
- Writes a new BIN, matching CUE and JSON report; never overwrites the source.

PAYLOAD PROFILES
----------------
Reconciled final-disc profile (Discs 1–3)
  File: FF8_CSR_1.69a_PSX_Field_Port_v1.1.0_FinalDisc.ff8psxcsr
  Version: 1.1.0
  SHA-256: 7c15da1549ad2b97cfaa2337d27c7d950802cd948b866cd6c0e6a2cc4a44bb09
  Manual changes:
    Disc 1: bggate_5.msd, bghoke_2.msd, bgmon_5.jsm, glclub1.jsm
    Disc 2: bchtl1a.jsm
    Disc 3: rgcock1.jsm, sscont1.jsm
  Previous seven field-name exceptions are no longer excluded in this profile.

Original CSR profile (Disc 4 only)
  File: FF8_CSR_1.69a_PSX_Field_Port_v1.0.1_OriginalCSR.ff8psxcsr
  Version: 1.0.1
  SHA-256: 02a29557ffb85531b2d6fcc4c13b4f112aef9ce50cc88c77c1a011460ee35d94
  Disc 4 delta: FF8_Disc4_CSR_1.69a_OriginalCSR_IncludeHeld.ff8delta
  The supplied final Disc 4 BIN hash is 0763d01eaccdc287a8b94f552c37b3c5251789047ecba9d4873a4589a0f2908c.
  This is an exact match for the original v1.0.1 IncludeHeld delta target.
  Disc 4 includes the four held-field payloads available on that disc:
    cwwood1, cwwood3, cwwood4, rgcock3
  The original v1.0.1 manifest retains historical exception metadata for seven
  fields. The Disc 4 IncludeHeld delta applies all four such fields present on
  Disc 4; they are not omitted from the resulting image.

ORIGINAL RETAIL SOURCE BIN IDENTITIES
-------------------------------------
Select the untouched original USA BIN for the selected disc.
The patcher rejects a different source image by size and SHA-256.

  Disc 1  732,271,680 bytes
          458e63272b480385a98dfd9c1c26cc6581d784ac612a5ec3a600d5d7c40da26
  Disc 2  692,932,128 bytes
          396f721a2ad90954ef0c9a9a8d80ac72a39e93b2af665c94b28af57f9f8d1337
  Disc 3  721,356,048 bytes
          da44e68d80a797a27b814629be86162d7375ba1c525d5d8c125740a301b92890
  Disc 4  694,475,040 bytes
          141038cd43f795755ab390af72821b153412c4f8d7a72e92942400046f083eaa

EXPECTED FINAL TARGET SHA-256
-----------------------------
  Disc 1  ee7cce35fbe957cd442280360d0e4b61986354501a71c3b3ceec61ac2196fbf2
  Disc 2  ff35e70915ef384d769d90f31af237b8eb731a362ea6f3a58c486e9b510e9c0e
  Disc 3  9bee11ec4a6a92bd99b740cc737833caba78185820f6d05c44052b48fad0c105
  Disc 4  0763d01eaccdc287a8b94f552c37b3c5251789047ecba9d4873a4589a0f2908c

HOW TO USE
----------
For end users, extract the generated Windows distribution ZIP and launch
FF8_CSR_1.69a_FinalDisc_Patcher.exe from its application folder. Keep the
_internal folder and all adjacent files with it. Python is not required.

For maintainers running the source GUI directly, Python 3.10+ with Tcl/Tk is
required; Launch_GUI.vbs and Launch_GUI.bat are optional source launchers.

VALIDATION AND LIMITATIONS
--------------------------
Discs 1–3 deltas were format-checked and self-applied against copies of the
supplied final images; each reproduced its exact target SHA-256. The Disc 4
archive was re-extracted successfully. Its BIN SHA-256 exactly matches the
original Disc 4 v2.2 IncludeHeld delta output hash, and the original payload
archive SHA-256 matches that delta's embedded CSR source archive identity.

The untouched original retail source BINs were not supplied. Consequently,
this build did not execute a retail-source-to-final end-to-end application
for any disc. The GUI does perform the source SHA-256 check and target hash
verification when run with the user's retail BINs.

No new emulator boot/gameplay test was performed. Structural and hash
validation does not certify bootability, crash-free operation, or freedom
from softlocks. Test the generated CUE files in an emulator.

FILES
-----
FF8_CSR_FinalDisc_Patcher.pyw                  Four-disc GUI patcher
ff8_delta_core.py                              Delta engine
FF8_CSR_1.69a_PSX_Field_Port_v1.1.0_FinalDisc.ff8psxcsr
                                               Reconciled Disc 1–3 payload
FF8_CSR_1.69a_PSX_Field_Port_v1.0.1_OriginalCSR.ff8psxcsr
                                               Original Disc 4 payload
FF8_Disc1/2/3_CSR_1.69a_FinalDisc.ff8delta    Reconciled Disc 1–3 deltas
FF8_Disc4_CSR_1.69a_OriginalCSR_IncludeHeld.ff8delta
                                               Original Disc 4 delta
Disc*_*.build-report.json                      Build/verification records
FINAL_DISC_AUDIT.txt                           Cross-disc audit
Launch_GUI.vbs / Launch_GUI.bat                Launchers
SHA256SUMS.txt                                 Package checksums

WINDOWS APPLICATION METADATA
----------------------------
CompanyName: FF8 Community
FileVersion: 1.0
ProductName: FF8 CSR Patcher
ProductVersion: 1.0

These are descriptive Windows version-resource strings. They are not an
Authenticode signature and do not cryptographically verify the publisher.

BUILD-KIT FILES
---------------
FF8_CSR_FinalDisc_Patcher_OneDir.spec   PyInstaller OneDir spec, UPX disabled
version_info.txt                       Windows file-version resource (1.0)
Build_Windows_OneDir.bat               Windows build and release script
make_release_package.py                SHA-256 manifest and ZIP generator
README_FOR_USERS.txt                   End-user instructions
SECURITY_AND_RELEASE_NOTES.txt         Security findings and release checklist
BUILD_ONEDIR.txt                       Maintainer build guide
