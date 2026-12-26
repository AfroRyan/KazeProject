# Compilation frontend progress

**Status (2026-12-25):** DP-33 SOND PCM binder is dump-backed. Collision OGGs
slice signed 16-bit BE samples from VICTOR.RES SOND region[3] descriptors.
Rates stay 2950/2939/2966 Hz. Flipper shell kept. Caption **Viber Coder: Ryan Fisher**.

Workspace: `games/compilation/` · repo `github.com/AfroRyan/KazeProject`

## Drive import (local only)

| Item | Location | In git? |
|---|---|---|
| LG USA full Redump (86 tracks + cue) | `/workspace/roms/lg_usa/` | **no** (gitignored) |
| Saturn BIOS **`mpr-17933.bin`** | `/workspace/bios/saturn/` MD5 **`3240872c70984b6cbfda1586cab68dbe`** · Drive file id `1Rv3fab7A-WumUQ4d6Jc94uuuEvcQy1TJ` | **no** |
| Saturn BIOS `sega_101.bin` | same · MD5 `85ec9ca4…` | **no** |
| Saturn BIOS `sega_100.bin` / `saturn_bios.bin` | same · MD5 `af5828fd…` | **no** |
| `vsaturn.bin` | same · MD5 `ac4e4b65…` | **no** |
| Mednafen firmware symlinks | `~/.mednafen/firmware/{mpr-17933,sega_101,sega_100}.bin` | local |
| Ymir IPL symlinks | `~/.local/share/StrikerX3/Ymir/roms/ipl/` | local |
| Derived MASK poly 1404B / segs **659** | `assets/physics/victor_MASK_*` | **yes** |
| Derived SOND oggs + catalog | `assets/physics/sfx/` | **yes** (PCM dump-backed) |
| `lg_phys.wasm` | `assets/physics/lg_phys.wasm` | **yes** |

Drive folder: https://drive.google.com/drive/folders/1KkH3hNpEG6isq-qKTFMRkrlvUHe16PTj  
(`system/` id `1L-YVcw7le0qm0HUrCbtwyEMfH8kiI23t`; USA zip id `1SAcw4QnW2iKjzcViGeq7fST1jrDyUzMw`;  
**`mpr-17933.bin` file id `1Rv3fab7A-WumUQ4d6Jc94uuuEvcQy1TJ`**)

## Delivered

| Item | Location |
|---|---|
| LG C harness | `games/last-gladiators/src/physics.{c,h}` · `harness/` |
| MASK contact_flags | `phys_mask_contact_flags_from_cmd` + seg default `0x0100` (DP-30) |
| Bounce | reads `contact_flags`, **not** RES word4 |
| MASK segs/poly | TOC MASK→BACK · poly 1404B · **659** segs (notes formerly said 653) |
| WASM | `assets/physics/lg_phys.wasm` (clang wasm32) |
| SOND | dump-backed `sfx/lg_ring_r4_{1,2,3}.ogg` + catalog rates 2950/2939/2966 |
| UV / menu shell | `games/compilation/` |
| Dog DMD/credits | caption **Viber Coder: Ryan Fisher** |

## Still missing / approximate

| Item | Notes |
|---|---|
| Flipper XY | Shell approx `0x1400/0x2c00 × 0x6800` (DP-29 unrecovered) |
| SNES/Necro FMV·CDDA | Named playlist slots only |
| Mednafen/ymir boot smoke | skipped — no `mednafen` binary on this VM |
| Bit-identical prior `physics.c` | Reconstructed from store contracts |

## DP-33 — SOND PCM binder

`extract-lg-sond-sfx.py` now walks VICTOR.RES SOND TOC region[3]
(`0x5e7c4`..`0xc0884`) and slices descriptors
`vol id addr 0 length 001f001f007f`. PCM is s16be at `region[3]+addr`.

| r4 | id | addr | file | frames | rate |
|---|---|---|---|---|---|
| 1 | 1 | `0x4a86` | `0x6324a` | 1949 | **2950 Hz** |
| 2 | 2 | `0x6b1c` | `0x652e0` | 3730 | **2939 Hz** |
| 3 | 3 | `0xe936` | `0x6d0fa` | 2642 | **2966 Hz** |

A.SH2 RingSfx `@0x060116E0` queues r4 ids; PCM tables live in VICTOR.RES.
Catalog `pcm_method`: `sond-region3-descriptor`. See `docs/internal/dp33-sond-pcm-binder.md`.

## DP-30 — MASK `contact_flags` binder

Host binder re-applied; bounce reads `contact_flags`. Seg load defaults `0x0100`.
Verify: `make -C games/last-gladiators/harness run` → **RESULT PASS**.

## DP-29 — Flipper XY

Shell pivots **`0x1400/0x2c00 × 0x6800`** unchanged.

## Verify

```bash
make -C games/last-gladiators/harness run
cd games/compilation && node tools/smoke-lg-harness.mjs && node tools/verify.mjs
python3 games/compilation/tools/extract-lg-mask-segs.py --res /tmp/lg-iso/fs/VICTOR.RES
python3 games/compilation/tools/extract-lg-sond-sfx.py --res /tmp/lg-iso/fs/VICTOR.RES
```
