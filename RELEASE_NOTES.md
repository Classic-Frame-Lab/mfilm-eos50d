# M-Film for Canon EOS 50D — UI-Fix3 Community Beta

**For EOS 50D with Canon firmware 1.0.9 only.**
Unofficial community-built modification of HNGSeries M-Film 0.2.1.

### What's changed

- Film names centered with adaptive size.
- Film / Shelf / Exposures navigation hints moved lower-left.
- Brighter and larger Home / Prints controls and trash / play icons.
- Brighter and larger battery and DSLR plate status labels.

### Important installation notes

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
