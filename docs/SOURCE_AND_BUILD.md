# EOS 50D UI-Fix3 GPL camera-side corresponding source

This archive contains the modified Canon EOS 50D camera-side M-Film module
sources, modification scripts and build files. The separately sold
desktop Darkrooms/RAW converter is NOT included.

## Original source and pinned dependencies

M-Film 0.2.1: https://github.com/HNGSeries/mfilm-canon-film-simulation
Pinned revision: `8de625ff36bdb5f4625f299affe4edd034d00ee8`

Magic Lantern simplified GPL source:
https://github.com/reticulatedpines/magiclantern_simplified
Pinned revision: `ed3e7c0dfacfdeaf3349dee73edf9e3621217462`

The `mfilm-camera-source/ml-dev` folder is the modified camera-side
source tree. `patch-scripts/` contains the complete V3 → V4.8 →
UI-Fix3 chain to reproduce the source modifications.

## Reproduce changes and compile on Linux

Clone original M-Film and checkout the pinned revision, then run:

```bash
python3 patch-scripts/apply_50d_uifix3.py /path/to/mfilm
```

Install the ARM cross-toolchain and other dependencies listed in the
public GitHub Actions build workflow. Clone the pinned Magic Lantern
simplified source and compile with:

```bash
export ML_SRC=/path/to/magiclantern_simplified
bash /path/to/mfilm/ml-dev/build_fork.sh 50D.109
```

The public project's GitHub Actions build workflow records the exact
dependencies, tests, and expected module hash.

Module `ML/modules/filmos.mo` reference:
285700 bytes; SHA256
`d26b83756c784b1dba12221edaa35d52b899e25adfaae0ea2569ef83f44411cc`

## Licensing

M-Film camera-side code and Magic Lantern are GPL-2.0. Film LUTs,
fonts, and other third-party materials have separate notices in
`THIRD_PARTY.md` and the original source files.
No Canon original firmware, private developer repository history,
paid desktop Darkrooms application, or personal photos are included.
