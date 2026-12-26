# DP-34 — Mednafen boot of Last Gladiators USA

Mednafen 1.29.0 (`/usr/games/mednafen`) booted the full USA Redump cue.

## Local-only inputs

- Dump: `/workspace/roms/lg_usa/Last Gladiators - Digital Pinball (USA) (4S)/` (86 tracks + cue)
- BIOS: `/workspace/bios/saturn/mpr-17933.bin` MD5 `3240872c70984b6cbfda1586cab68dbe`
- Firmware links: `~/.mednafen/firmware/{mpr-17933,sega_101}.bin`

Do not commit BIOS, ISO, or cue/bin tracks.

## Result

TOC Last Track **86**. Header `SGID T-4804H`, `SGAREA UBL`, Region `0x4`.
Visible sequence: KAZe Co., Ltd. logo → LAST GLADIATORS title → Bloody Arena attract.

Ymir was not installed. No `/dev/snd` on this VM; SDL audio still initialized.
