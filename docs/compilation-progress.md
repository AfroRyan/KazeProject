# Compilation frontend progress

**Status (2027-01-02):** DP-35 filled named SNES/Necro FMV·CDDA playlist slots
with derived rips. Shell playback is wired. Flipper shell kept. Caption
**Viber Coder: Ryan Fisher**.

Workspace: `games/compilation/` · repo `github.com/AfroRyan/KazeProject`

## Drive import (2026-11-24)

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
| Derived SOND oggs + catalog | `assets/physics/sfx/` | **yes** (PCM heuristic) |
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
| SOND | `sfx/lg_ring_r4_{1,2,3}.ogg` + catalog rates 2950/2939/2966 |
| UV / menu shell | `games/compilation/` |
| Dog DMD/credits | caption **Viber Coder: Ryan Fisher** |
| SNES/Necro/LG playlist media | Derived ogg/webm under `games/compilation/assets/{audio,fmv}` |

## Still missing / approximate

| Item | Notes |
|---|---|
| Flipper XY | Shell approx `0x1400/0x2c00 × 0x6800` (DP-29 unrecovered) |
| Dark Knowledge spoken line | Slot filled with live Necro **TILT** audio; SOUND.RES/CDDA/Whisper did not recover “It’s Dark Knowledge, beware.” |
| SOND PCM binder | Ogg slices are **heuristic** high-variance runs on this `main` tree; dump-backed binder is PR #1 |
| Mednafen/ymir boot smoke | skipped on `main`; DP-34 boot succeeded on PR #2 |
| Bit-identical prior `physics.c` | Reconstructed from store contracts |

## DP-35 — SNES/Necro FMV·CDDA slots

Drive dumps found: BTM USA, SP2 Japan, Necronomicon Japan, LG USA. No named
dump was missing. ROMs/ISO/cue/bin stay local-only.

| Slot | File | Source |
|---|---|---|
| BTM tables | `btm_table_{jj,bb,wz}.ogg` | snes9x live capture |
| SP2 tables | `sp2_table_{ss,se,st}.ogg` | snes9x live capture |
| BTM ending / credits | `btm_ending.webm` · `credits_btm.ogg` | staff roll 18.6s |
| SP2 ending / credits | `sp2_ending.webm` · `credits_sp2.ogg` | staff roll 29.8s |
| LG CDDA / opening | table + `credits_lg` oggs · `lg_opening.webm` | USA CDDA + AUTODEMO.CPK |
| Necro CDDA / FMV | Arkham/Bloody/Dreamlands/credits · realms/outro webm | JP CDDA + AVI |
| Dark Knowledge clip | `necro_clip_dark_knowledge.ogg` | live Arkham tilt 8.2s |

Verify: native harness **RESULT PASS**; smoke **RESULT PASS**; `verify.mjs` **VERIFY OK**.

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
