#!/usr/bin/env python3
"""Extract LG Victors SOND ring PCM → WAV/OGG + sond_catalog.json (needs RES).

Dump-backed binder (DP-21 / DP-33):
  VICTOR.RES TOC 'SOND' → five u32s: region[0..3] + end.
  USA: region[3] 0x5e7c4 .. 0xc0884 (HITS TOC offset is 0xc0dc8).
  Descriptors: vol:u16 id:u16 addr:u16 0:u16 length:u16 001f 001f 007f
  PCM = signed 16-bit BE at (region[3] + addr) for length bytes (odd → −1).
  id matches RingSfx r4. Pitch block before each descriptor:
    layer:u16 + pitch:u16 (OCT<<11|FNS)
    rate_hz = 44100 * (FNS+1024)/1024 * 2^OCT   (DP-27)
  Multi-voice: same PCM, per-slot FNS (DP-28).
  A.SH2 RingSfx @0x060116E0 queues r4 ids; PCM lives in VICTOR.RES.
"""
from __future__ import annotations

import argparse
import json
import struct
import subprocess
import sys
import wave
from array import array
from pathlib import Path

SOND_REGION3 = 0x5E7C4
SOND_REGION3_END = 0xC0884  # SOND TOC 5th offset (HITS starts 0xc0dc8)
DESC_TRAILER = bytes.fromhex("001f001f007f")

# Primary collision rings (DP-21/27): RingSfx r4 → descriptor id + PCM addr
PRIMARY = [
    {"r4": 1, "id": 1, "addr": 0x4A86, "pitch": 0xE048},
    {"r4": 2, "id": 2, "addr": 0x6B1C, "pitch": 0xE044},
    {"r4": 3, "id": 3, "addr": 0xE936, "pitch": 0xE04E},
]


def signed4(n: int) -> int:
    n &= 15
    return n - 16 if n >= 8 else n


def decode_pitch(pitch: int) -> tuple[int, int, int]:
    oct_ = signed4((pitch >> 11) & 15)
    fns = pitch & 0x3FF
    rate = round(44100.0 * (fns + 1024) / 1024.0 * (2.0 ** oct_))
    return oct_, fns, rate


def parse_sond_regions(data: bytes) -> tuple[int, int]:
    """Return (region3_start, region3_end) from SOND TOC; fall back to known USA offsets."""
    i = data.find(b"SOND")
    if i < 0:
        return SOND_REGION3, SOND_REGION3_END
    # SOND + 5×u32 offsets (low 24 bits): r0, r1, r2, r3, end. Next tag is HITS.
    offs = []
    p = i + 4
    for _ in range(5):
        if p + 4 > len(data):
            break
        offs.append(struct.unpack_from(">I", data, p)[0] & 0xFFFFFF)
        p += 4
    r3 = offs[3] if len(offs) > 3 else SOND_REGION3
    end = offs[4] if len(offs) > 4 else SOND_REGION3_END
    return r3, end


def parse_descriptors(data: bytes, r3: int, r3_end: int) -> list[dict]:
    descs: list[dict] = []
    start = r3
    while True:
        hit = data.find(DESC_TRAILER, start, r3_end)
        if hit < 0:
            break
        off = hit - 10
        if off < r3:
            start = hit + 1
            continue
        vol, sid, addr, zero, length, t0, t1, t2 = struct.unpack_from(">8H", data, off)
        if (t0, t1, t2) != (0x001F, 0x001F, 0x007F) or zero != 0:
            start = hit + 1
            continue
        pitch = None
        layer = None
        for back in range(2, 28, 2):
            po = off - back
            if po < r3:
                break
            w = struct.unpack_from(">H", data, po)[0]
            if (w & 0xF000) in (0xE000, 0xF000):
                pitch = w
                if po >= r3 + 2:
                    layer = struct.unpack_from(">H", data, po - 2)[0]
                break
        rec = {
            "off": off,
            "vol": vol,
            "id": sid,
            "addr": addr,
            "length": length,
            "pitch": pitch,
            "layer": layer,
        }
        if pitch is not None:
            rec["oct"], rec["fns"], rec["rate_hz"] = decode_pitch(pitch)
        descs.append(rec)
        start = hit + 1
    return descs


def slice_pcm_s16be(data: bytes, r3: int, r3_end: int, addr: int, length: int) -> bytes:
    """Return little-endian s16 PCM bytes for WAV (source is BE)."""
    file_off = r3 + addr
    nbytes = length & ~1  # DP-21: odd length truncates 1 byte
    if file_off < r3 or file_off + nbytes > r3_end or file_off + nbytes > len(data):
        raise ValueError(f"PCM slice OOB file {file_off:#x} len {nbytes}")
    be = data[file_off : file_off + nbytes]
    samples = struct.unpack(">" + "h" * (nbytes // 2), be)
    return array("h", samples).tobytes()


def write_wav(path: Path, pcm_le: bytes, rate: int) -> None:
    with wave.open(str(path), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm_le)


def write_ogg(wav_path: Path, ogg_path: Path) -> bool:
    r = subprocess.run(
        ["ffmpeg", "-y", "-i", str(wav_path), "-c:a", "libvorbis", "-q:a", "4", str(ogg_path)],
        capture_output=True,
    )
    return r.returncode == 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", type=Path)
    ap.add_argument("--fs", type=Path, default=Path("/tmp/lg-iso/fs"))
    ap.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "assets" / "physics" / "sfx",
    )
    args = ap.parse_args()

    res = args.res
    if res is None:
        for p in (args.fs / "VICTOR.RES", args.fs / "victor.res"):
            if p.is_file():
                res = p
                break
    if res is None or not res.is_file():
        print("VICTOR.RES not found — cannot extract SOND (no invented PCM).", file=sys.stderr)
        return 2

    data = res.read_bytes()
    r3, r3_end = parse_sond_regions(data)
    descs = parse_descriptors(data, r3, r3_end)
    if not descs:
        print("No SOND descriptors found in region[3]", file=sys.stderr)
        return 3

    args.out.mkdir(parents=True, exist_ok=True)
    primary_out = []
    pcm_ok = True

    for spec in PRIMARY:
        matches = [
            d
            for d in descs
            if d["id"] == spec["id"] and d["addr"] == spec["addr"]
        ]
        if not matches:
            print(
                f"missing descriptor id={spec['id']} addr={spec['addr']:#x}",
                file=sys.stderr,
            )
            return 4
        # Prefer the pitch named in DP-27; else first match
        chosen = next((d for d in matches if d.get("pitch") == spec["pitch"]), matches[0])
        pitch = chosen.get("pitch") or spec["pitch"]
        oct_, fns, rate = decode_pitch(pitch)
        pcm = slice_pcm_s16be(data, r3, r3_end, chosen["addr"], chosen["length"])
        frames = len(pcm) // 2
        wav_path = args.out / f"lg_ring_r4_{spec['r4']}.wav"
        ogg_path = args.out / f"lg_ring_r4_{spec['r4']}.ogg"
        write_wav(wav_path, pcm, rate)
        ogg_ok = write_ogg(wav_path, ogg_path)
        if not ogg_ok:
            pcm_ok = False
        voices = []
        for d in matches:
            if d.get("pitch") is None:
                continue
            voices.append(
                {
                    "pitch": hex(d["pitch"]),
                    "oct": d["oct"],
                    "fns": d["fns"],
                    "rate_hz": d["rate_hz"],
                    "layer": d["layer"],
                    "desc_off": hex(d["off"]),
                }
            )
        primary_out.append(
            {
                "r4": spec["r4"],
                "id": spec["id"],
                "addr": hex(spec["addr"]),
                "length": chosen["length"],
                "frames": frames,
                "pcm_file_off": hex(r3 + chosen["addr"]),
                "pcm_bytes": len(pcm),
                "format": "s16be",
                "pitch": hex(pitch),
                "oct": oct_,
                "fns": fns,
                "rate_hz": rate,
                "voices": voices,
                "wav": wav_path.name,
                "ogg": ogg_path.name if ogg_ok else None,
            }
        )
        print(
            f"r4={spec['r4']} id={spec['id']} addr={spec['addr']:#x} "
            f"file={r3+chosen['addr']:#x} frames={frames} rate={rate}Hz"
        )

    # Multi-voice rates from dump descriptors (DP-28)
    multivoice = {}
    for spec in PRIMARY:
        matches = [d for d in descs if d["id"] == spec["id"] and d["addr"] == spec["addr"]]
        rates = [d["rate_hz"] for d in matches if d.get("rate_hz")]
        multivoice[str(spec["r4"])] = {
            "n_voices": len(matches),
            "rates_hz": rates,
            "addr": hex(spec["addr"]),
        }

    catalog = {
        "note": "Dump-backed SOND region[3] descriptor binder (DP-33); PCM s16be at region3+addr",
        "pcm_method": "sond-region3-descriptor",
        "pcm_extracted": pcm_ok,
        "region3": hex(r3),
        "region3_end": hex(r3_end),
        "descriptor": "vol:u16 id:u16 addr:u16 0:u16 length:u16 001f 001f 007f",
        "primary": primary_out,
        "multivoice": multivoice,
        "r5": {"case8": 5, "type5_10": 1, "gain_scale": "r5/5"},
        "descriptor_count": len(descs),
        "ash2": {
            "ringsfx_va": "0x060116E0",
            "play_va": "0x06064412",
            "note": "A.SH2 RingSfx queues r4 ids; PCM descriptors live in VICTOR.RES SOND region[3]",
        },
    }
    (args.out / "sond_catalog.json").write_text(json.dumps(catalog, indent=2) + "\n")
    print(f"wrote catalog pcm_method={catalog['pcm_method']} → {args.out}")
    return 0 if pcm_ok else 5


if __name__ == "__main__":
    sys.exit(main())
