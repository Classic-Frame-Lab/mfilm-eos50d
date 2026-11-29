# M-Film for Canon EOS 50D — UI-Fix3 Community Beta

**For EOS 50D with Canon firmware 1.0.9 only.**
Unofficial community-built modification of HNGSeries M-Film 0.2.1.

### What's changed

- Film names centered with adaptive size.
- Film / Shelf / Exposures navigation hints moved lower-left.
- Brighter and larger Home / Prints controls and trash / play icons.
- Brighter and larger battery and DSLR plate status labels.

### Important installation notes

**Step 1 — official prerequisite (by HNGSeries):** [M-Film v0.2.1 complete camera ZIP for Canon EOS 50D / 1.0.9](https://github.com/HNGSeries/mfilm-canon-film-simulation/releases/download/v0.2.1/M-Film-camera-50D.109.zip). Install following the [original release instructions](https://github.com/HNGSeries/mfilm-canon-film-simulation/releases/tag/v0.2.1).

**Step 2 — this community update:** [Classic Frame Lab UI-Fix3 module-only ZIP](https://github.com/Classic-Frame-Lab/mfilm-eos50d/releases/download/v4.8-uifix3-beta/ClassicFrameLab_EOS50D_UIFix3_Module_Only.zip). Back up the entire CF card, then replace only `ML/modules/filmos.mo` with the camera powered off.

The original complete installer is hosted by HNGSeries; we do not redistribute it as our own asset.

This is a **module-only update**, NOT a complete camera installer.

**Prerequisite:** The original M-Film 0.2.1 camera edition must already be
installed on a Canon EOS 50D running Canon firmware 1.0.9.

Download the original installer from the
[HNGSeries M-Film project](https://github.com/HNGSeries/mfilm-canon-film-simulation).
Back up your full CF card, including its **original filmos.mo**. Then, with the
camera powered OFF, copy the new `ML/modules/filmos.mo` from this release to the
same location on the CF card. Carefully test after safely ejecting the card.
Restore the prior module from backup if it malfunctions.

### Validation

The author confirmed successful on-camera update and boot on **one EOS 50D**.
It is not tested as a clean installer and is not guaranteed on other units.
Use at your own risk. No warranty, no active maintenance.

### Files

- `ClassicFrameLab_EOS50D_UIFix3_Module_Only.zip`: camera module + notes + GPL/attribution
- `EOS50D_UIFix3_Camera_Source.zip`: corresponding modified camera source and full patch chain
- `ClassicFrameLab_EOS50D_UIFix3_SHA256.txt`: checksums

Original M-Film by HNGSeries; built on Magic Lantern (GPL-2.0).
Separate paid computer Darkrooms and RAW-processing software are not included.
