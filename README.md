![Banner_thebois](Thebois_banner.png)
---
# FF8 PSX CSR (NTSC-U)

Patcher and Port for Final Fantasy 8 images, specifically for Emulator.

Cutscene Remover mod for the Final Fantasy VIII .bins. The mod was made specifically for speedrun.

Original version from PC ported into PSX.

**This modification doesn't provide game files, users should provide their own. (NTSC-U)**

Special Thanks to [Seifer, Original creator of the entire CSR PC ver.](https://github.com/Dzoiver/FF8CSR)

HUGE Thanks to [myst6re, For the Deling application.](https://github.com/myst6re/deling)

[FF8 PSX Q+Z Notes](https://docs.google.com/document/d/1i9HAA_24UVaiQhkO9J2IkjqGL0SfoMgVf9S2M_gkY3M/edit?usp=sharing)
# Download:

Latest Github [Stable release](https://github.com/callmequack/FF8PSXCSR/releases)

[Google Drive Folder](https://drive.google.com/drive/folders/1T6ugNATS11JWN97KSEYpDnPfKzHH_z2U?usp=sharing)

# Installation:

- Download the .zip and unpack
- Run FF8_CSR_1.69a_FinalDisc_Patcher.exe
- Select your unmodified game Disk 
- Select Output direction for the new modified version  
- Press Apply Patch

**By default, the application will never write the SOURCE BIN and will output a new file instead of editing**
**Aware! There is no way to revert the patching, do the patching in a copy of your original game files and always keep Back-ups!**


---
# Differences vs PC:

1.4
- Fixed a FMV that would sometimes play but sometimes not (Missile base after BGH)

- Fixed Patcher not restoring 1 FMV in Train Heist sequence ```tilink1```
---
1.3
- Instability issue fixed in Disc 2 that resulted in unexpected crash (Missile base after BGH)
  - No gameplay changes.
  
- CSR Break Music change option removed due to resulting in unexpected crash after using this option repeatedly.
---
1.2
- Instability issue fixed in Disc 2 that resulted in unexpected crashes (Taking elevator to MD Level for first time)
   - No gameplay changes.

- Instability issues fixed in Disc 1 that resulted in unexpected crashes (Very start of the game until leaving Balamb Garden)
   - No gameplay changes.
 
- Revisited Fujin Raijin Sequence (bchtl1a), forgot a sequence before 2nd fight causing 20 seconds of Black screen.
    - 2nd Fight starts instantly now.
 
---  
1.1
- Instability issue fixed after Train Heist Minigame in Timber caused unexpected crashes.
  - Restored original fields: ```tilink1 | tilink 2 | tiyane 1 | tiyane 2 | tiyane 3```
  - This original sequence is going to be kept intentionally due to Q+Z routing taking profit for steps/seed paycheck. (Until further revision)
---
1.0:
- Softlock fixed in bgmon_5 (Squall and Quistis Secret Area Visit): **mapjump 248>247**
  - bgsecr1 now shows up for 1 or 2 seconds, proceeds as normal to bgsecr2


- Softlock fixed in glclub1 (Laguna Dream 1 Hotel conversation Laguna/Kiros/Ward): Restored original "sitdown" script
  - Field music sequence plays as intended
  - Manually edited sequence to resemble CSR


- Softlock fixed in bchtl1a (After Fujin and Raijin Fight inside Hotel): Restored original director script
  - Manually adjusted textboxes and animations
  - Big discrepancy versus PC, Editable in the future
  - Field doesn't end instantly after 2nd fight, Current behaviour includes some animations and textboxes not present in PC CSR


- No Softlock: Eyes on Me Skip in glcock1 / glcock3: Text box not visible
  - Added black **fcolsub** to remove Black screen
  - Not original intended behaviour, doesn't impact gameplay


- *Conditional* Softlock when bringing Irvine into Space sscont1
  - Added **throughon** script to Irvine
  - Behaviour to investigate:
    - **gotopod** script is present but Irvine doesn't move, Ellone runs into him but animation cannot finish 
  
# Testing

- Confirmed working:
    - Card Tracking and Manipulation
        - Early Quistis Turbo Insta Mash
    - Caraway Code Pole Counting
        - Hard Reset yields code 052
    - Anacoundeur, Rinoa Naming and Cid Skip
    - Final Party Manipulation

- I tested in DuckStation 0.1-6915-g5a185654 (Personally 0 crashes)
  - Execution mode: Recompiler (Fastest)
  - Async Readahead: 8 sectors
  - Read Speedup: 3x (6x speed)
  - Seek Speedup: Infinite/Instantaneous
  - Direct3D 11
  - Disk 1 Serial: SLUS-00892
  - Disk 2 Serial: SLUS-00908
  - Disk 3 Serial: SLUS-00909
  - Disk 4 Serial: SLUS-00910

**Be wary of potential crashes in other Emulator versions**

- If Crashes happen, try these settings:
    - Change Read Speedup to 2x
    - Seek Speedup to Normal
    - Renderer: D3D13 or Vulan

More research to be conducted in order to address more stable Emulator software or Version / Patching if the issue lays there.

---
# How does it work?

I heavily used ChatGPT for the mass reading and validating of files/scripts/SHAs

- Opens game.bin
- Opens imgdiscX.bin
- Opens and unpacks FIELD.bin
- Locates all sectors corresponding to CSR 
- Keeps original script naming convention true to PSX 
- Transplants the entire CSR mod into .msd .lzk .lzs .dat files (Payload)
- Patcher logic, analysis and validation

**ALL of the changes done in order to make the mod fully playable from START to END have been done by me, AI assisted me in learning and reduced the workload for the fields outside of my current capabilities**

---

# Credits:

**GIGA SPECIAL SHOUTOUT To:** 
- [**Jackcappe**](https://twitch.tv/Jackcappe), for believing in me so much, more than myself, and testing so extensively and making this possible!
- [**MikeDoesAudio**](https://twitch.tv/mikedoesaudio), for being so willing to help even with limited time
- [**Meteor62**](https://twitch.tv/Meteor62), for testing and helping
- [**ElRuinel**](https://twitch.tv/elruinel), for testing emu stability
- [**TiredPleb**](https://twitch.tv/TiredPleb_), for testing MacOS stability

I also Stream at [**Twitch.tv/callmequack**](https://twitch.tv/callmequack)

I want to thanks again **Seifer and myst6re**, without their work, this couldn't have been possible!

Thanks to every passionate fan that dedicated their time for any resources regarding modding!

# VirusTotal Report:


https://www.virustotal.com/gui/file/b0f8765329ad8ed38cbd5d03a5250468b44efbcf36c4af28b03d9aafe591cc78/detection



