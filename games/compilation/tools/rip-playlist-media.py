#!/usr/bin/env python3
"""Rip named Ultimate Conquest FMV/CDDA slots from local dumps.

Reads Saturn cue/bin and extracted ISO files under /workspace and /tmp.
Writes derived ogg/webm under games/compilation/assets/{audio,fmv}.
Never writes cue/bin/ISO/AVI/CPK into the repo.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "assets" / "audio"
FMV = ROOT / "assets" / "fmv"

LG_DIR = Path("/workspace/roms/lg_usa/Last Gladiators - Digital Pinball (USA) (4S)")
NECRO_DIR = Path(
    "/workspace/roms/necro/Digital Pinball - Necronomicon (Japan) (1)"
)
LG_ISO = Path("/tmp/lg-iso/fs")
NECRO_ISO = Path("/tmp/necro-iso/fs")

# Disc track N holds CDDA. Mapping: Sega Retro LG list; Zophar Necro list.
# Durations on the USA/JP dumps match those public lists.
CDDA_SLOTS = [
    # slot, dump dir, disc track, public title
    ("lg_table_glad", LG_DIR, 3, "Gladiators Main BGM"),
    ("lg_table_rose", LG_DIR, 24, "Knight of The Roses Main BGM"),
    ("lg_table_drago", LG_DIR, 47, "Dragon Showdown Main BGM"),
    ("lg_table_war", LG_DIR, 66, "Warlock Main BGM"),
    ("credits_lg", LG_DIR, 86, "Game Select & Option"),
    ("necro_arkham", NECRO_DIR, 3, "Arkham 1"),
    ("necro_bloody", NECRO_DIR, 18, "Cult of the Bloody Tongue 1"),
    ("necro_dreamlands", NECRO_DIR, 33, "Dream Lands 1"),
    ("credits_necro", NECRO_DIR, 45, "Necronomicon"),
]

FMV_SLOTS = [
    # slot, source, note
    ("lg_opening", LG_ISO / "AUTODEMO.CPK", "LG AUTODEMO.CPK Cinepak attract/opening"),
    ("necro_realms_1", NECRO_ISO / "NECRO" / "ARKHAM.AVI", "Arkham Realms TrueMotion"),
    ("necro_realms_2", NECRO_ISO / "NECRO" / "BLOOD.AVI", "Bloody Tongue Realms TrueMotion"),
    ("necro_outro", NECRO_ISO / "NECRO" / "EPILOGUE.AVI", "Necro epilogue TrueMotion"),
]


def parse_cue(cue_path: Path) -> list[dict]:
    tracks: list[dict] = []
    cur: dict | None = None
    for raw in cue_path.read_text(errors="replace").splitlines():
        line = raw.strip()
        m = re.match(r'FILE "([^"]+)"', line)
        if m:
            cur = {"file": m.group(1), "index01": "00:00:00", "mode": ""}
            tracks.append(cur)
            continue
        if cur is None:
            continue
        m = re.match(r"TRACK (\d+) (\S+)", line)
        if m:
            cur["num"] = int(m.group(1))
            cur["mode"] = m.group(2)
            continue
        m = re.match(r"INDEX 01 (\d+:\d+:\d+)", line)
        if m:
            cur["index01"] = m.group(1)
    return tracks


def msf_to_seconds(msf: str) -> float:
    mm, ss, ff = (int(x) for x in msf.split(":"))
    return mm * 60 + ss + ff / 75.0


def find_track(dump_dir: Path, num: int) -> tuple[Path, float]:
    cue = next(dump_dir.glob("*.cue"))
    tracks = parse_cue(cue)
    for t in tracks:
        if t.get("num") == num:
            return dump_dir / t["file"], msf_to_seconds(t["index01"])
    raise FileNotFoundError(f"track {num} in {cue}")


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd), flush=True)
    subprocess.check_call(cmd)


def rip_cdda(slot: str, dump_dir: Path, track: int, title: str) -> dict:
    src, skip = find_track(dump_dir, track)
    if not src.is_file():
        raise FileNotFoundError(src)
    AUDIO.mkdir(parents=True, exist_ok=True)
    out = AUDIO / f"{slot}.ogg"
    run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "s16le",
            "-ar",
            "44100",
            "-ac",
            "2",
            "-ss",
            f"{skip:.4f}",
            "-i",
            str(src),
            "-c:a",
            "libvorbis",
            "-q:a",
            "5",
            str(out),
        ]
    )
    return {
        "slot": slot,
        "path": f"assets/audio/{out.name}",
        "source": src.name,
        "track": track,
        "title": title,
        "skip_pregap_s": round(skip, 4),
        "bytes": out.stat().st_size,
    }


def rip_fmv(slot: str, src: Path, note: str) -> dict:
    if not src.is_file():
        raise FileNotFoundError(src)
    FMV.mkdir(parents=True, exist_ok=True)
    out = FMV / f"{slot}.webm"
    # Scale 160x160 Saturn TM1 (DAR 2:1) up to 320x160 for playback.
    vf = "scale=320:160:flags=neighbor,setsar=1"
    run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(src),
            "-vf",
            vf,
            "-c:v",
            "libvpx",
            "-b:v",
            "600k",
            "-c:a",
            "libvorbis",
            "-q:a",
            "4",
            str(out),
        ]
    )
    return {
        "slot": slot,
        "path": f"assets/fmv/{out.name}",
        "source": src.name,
        "note": note,
        "bytes": out.stat().st_size,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-fmv", action="store_true")
    ap.add_argument("--skip-cdda", action="store_true")
    args = ap.parse_args()

    catalog = {"cdda": [], "fmv": [], "missing": []}

    if not args.skip_cdda:
        for slot, dump, track, title in CDDA_SLOTS:
            try:
                catalog["cdda"].append(rip_cdda(slot, dump, track, title))
            except Exception as exc:  # noqa: BLE001
                catalog["missing"].append({"slot": slot, "error": str(exc)})
                print("MISSING", slot, exc, file=sys.stderr)

    if not args.skip_fmv:
        for slot, src, note in FMV_SLOTS:
            try:
                catalog["fmv"].append(rip_fmv(slot, src, note))
            except Exception as exc:  # noqa: BLE001
                catalog["missing"].append({"slot": slot, "error": str(exc)})
                print("MISSING", slot, exc, file=sys.stderr)

    AUDIO.mkdir(parents=True, exist_ok=True)
    cat_path = AUDIO / "playlist_rip_catalog.json"
    if cat_path.is_file():
        prev = json.loads(cat_path.read_text())
        for key in ("snes", "dumps"):
            if key in prev and key not in catalog:
                catalog[key] = prev[key]
    cat_path.write_text(json.dumps(catalog, indent=2) + "\n")
    print(json.dumps(catalog, indent=2))
    return 1 if catalog["missing"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
