# DP-33 — dump-backed SOND PCM binder

Replace heuristic high-variance 8-bit OGG slices with VICTOR.RES SOND
descriptor PCM. Rates stay OCT/FNS dump-backed (DP-27).

## Trace

LG USA `VICTOR.RES` TOC `SOND` @ `0xe8`:

```
0x575d8  0x5c6ac  0x5c6d4  0x5e7c4  0xc0884
```

Region[3] is `0x5e7c4`..`0xc0884` (401600 B). HITS TOC offset is `0xc0dc8`.
Descriptors live only in region[3]:

`vol:u16 id:u16 addr:u16 0:u16 length:u16 001f 001f 007f`

76 zero-slot descriptors (92 trailers; 16 extra trailers use a non-zero 4th
field and ids `0x22`/`0x23`). PCM = signed 16-bit BE at `region[3]+addr`,
odd length truncates 1 byte. `id` matches RingSfx `r4`.

A.SH2 has RingSfx VA `0x060116E0` (91 literals) and play `@0x06064412`.
A.SH2 `SOND` strings are resource names, not PCM tables. Collision sample
addrs `0x4a86` / `0x6b1c` / `0xe936` are **PCM offsets**, not sample ids.

## Primary rings

| r4 | id | addr | file | length | frames | pitch | rate |
|---|---|---|---|---|---|---|---|
| 1 | 1 | `0x4a86` | `0x6324a` | 3899 | 1949 | `0xe048` | 2950 Hz |
| 2 | 2 | `0x6b1c` | `0x652e0` | 7461 | 3730 | `0xe044` | 2939 Hz |
| 3 | 3 | `0xe936` | `0x6d0fa` | 5285 | 2642 | `0xe04e` | 2966 Hz |

WAV PCM matches the dump slice. Multi-voice rates unchanged (DP-28):
id2 `2939/2966/2966`; id3 `2966/2937/2937/2937`.

## Host

- Tool: `games/compilation/tools/extract-lg-sond-sfx.py`
- Assets: `lg_ring_r4_{1,2,3}.ogg` + `sond_catalog.json`
- Catalog `pcm_method`: `sond-region3-descriptor`
- Smoke asserts rates, frames, file offsets, TOC bounds

## Verify

`python3 games/compilation/tools/extract-lg-sond-sfx.py --res /tmp/lg-iso/fs/VICTOR.RES`  
`node games/compilation/tools/smoke-lg-harness.mjs` → **RESULT PASS**  
`node games/compilation/tools/verify.mjs` → **VERIFY OK**
