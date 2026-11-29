# M-Film for Canon EOS 50D — UI-Fix3 Community Beta

**Classic Frame Lab** publishes a free, unofficial **camera-module-only**
adaptation of [M-Film by HNGSeries](https://github.com/HNGSeries/mfilm-canon-film-simulation),
based on the [Magic Lantern](https://magiclantern.fm) camera framework.

> **Supported hardware:** Canon EOS 50D, Canon firmware **1.0.9** (`50D.109`) ONLY.
> Not for other Canon cameras or firmware versions. The firmware is **not 1.0.95**.

## Download

Go to the [Releases](../../releases/tag/v4.8-uifix3-beta) section to obtain:

- `ClassicFrameLab_EOS50D_UIFix3_Module_Only.zip`: the modified `ML/modules/filmos.mo`,
  safety instructions, and licenses.
- `EOS50D_UIFix3_Camera_Source.zip`: corresponding modified camera-side source,
  build scripts, license and attribution.
- `ClassicFrameLab_EOS50D_UIFix3_SHA256.txt`: file integrity verification.

## Installation

**This is not a clean-install package.** An existing M-Film **0.2.1** installation
for Canon EOS 50D firmware 1.0.9 is required. Obtain the ORIGINAL installation
from [the author](https://github.com/HNGSeries/mfilm-canon-film-simulation).
Follow the author's installation and safety documentation, then:

1. Power off, remove CF card and make a **complete backup** of the CF card.
2. Replace **only** `ML/modules/filmos.mo` from this release.
3. Safely eject the card, reinsert, power on and test the interface.
4. If anything fails, power off and restore the ORIGINAL backed-up module.

Do **not** install this release on other camera models or firmware versions.
Read the full `README_FIRST.txt` inside the module ZIP before proceeding.

## UI-Fix3 changes

1. Centered film names, with adaptive sizing for long stock names.
2. Lower-left Film / Shelf / Exposures prompts, clear of film details.
3. Larger, brighter Home / Prints hints and trash / play symbols.
4. Brighter, larger battery, SHUTTER / APERTURE / FRAME, `f` and `/36` on the DSLR plate.

## Test status

The maintainer confirmed a successful **module update and boot** on one
Canon EOS 50D running Canon firmware 1.0.9. This does **not** establish
universally safe operation, nor does it constitute a complete-install test.
No warranty is provided. **This project is not actively maintained.**

## Author acknowledgement and license

- Original camera software: **HNGSeries M-Film 0.2.1**.
- Camera extension framework: **Magic Lantern**.
- Camera-side modified source: **GPL-2.0**; see [LICENSE](LICENSE) and source ZIP.
- Third-party attribution: [THIRD_PARTY.md](THIRD_PARTY.md).
- The **paid desktop Darkrooms / computer RAW converter is NOT included**.
- The module-only release contains **no film LUT distribution**.
- This is not endorsed by Canon, M-Film's original author, or Magic Lantern.

Source provenance: upstream M-Film `8de625ff36bdb5f4625f299affe4edd034d00ee8`,
Magic Lantern simplified `ed3e7c0dfacfdeaf3349dee73edf9e3621217462`.
