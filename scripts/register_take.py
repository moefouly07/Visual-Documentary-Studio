"""Register a voice take in an episode manifest: checksum, format, duration, loudness, true peak.

Usage: python scripts/register_take.py audio/manifests/<episode>.json scene-001 audio/voiceover/scene-001/take-001.wav

Measurements come from ffprobe and ffmpeg (ebur128). They describe the file, not the performance:
dialect, pronunciation and emotion are judged by the owner listening.
"""
from __future__ import annotations
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def probe(path: Path) -> dict:
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "a:0",
        "-show_entries", "stream=codec_name,sample_rate,bits_per_sample,bits_per_raw_sample,channels:format=duration",
        "-of", "json", str(path)], text=True)
    data = json.loads(raw)
    if not data.get("streams"):
        raise SystemExit(f"no audio stream in {path}")
    return data


def loudness(path: Path) -> tuple[float | None, float | None]:
    out = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    summary = out.rsplit("Summary:", 1)[-1]
    lufs = re.search(r"I:\s+(-?[\d.]+)\s+LUFS", summary)
    peak = re.search(r"Peak:\s+(-?[\d.]+)\s+dBFS", summary)
    return (float(lufs.group(1)) if lufs else None, float(peak.group(1)) if peak else None)


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print(__doc__)
        return 2
    manifest_path, scene_id, file_arg = Path(argv[1]), argv[2], Path(argv[3])
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    scene = next((s for s in manifest["scenes"] if s["id"] == scene_id), None)
    if scene is None:
        print(f"scene not found in manifest: {scene_id}")
        return 1
    if not scene["text"].get("approved"):
        print(f"refusing: text for {scene_id} is not approved; approve the text before registering voice takes")
        return 1
    info = probe(file_arg)
    stream = info["streams"][0]
    bits = int(stream.get("bits_per_raw_sample") or stream.get("bits_per_sample") or 0) or None
    lufs, peak = loudness(file_arg)
    try:
        rel = file_arg.resolve().relative_to(ROOT / "audio").as_posix()
    except ValueError:
        rel = file_arg.as_posix()
    take = {
        "file": rel,
        "sha256": hashlib.sha256(file_arg.read_bytes()).hexdigest(),
        "codec": stream.get("codec_name"),
        "sample_rate_hz": int(stream["sample_rate"]),
        "bit_depth": bits,
        "channels": stream.get("channels"),
        "duration_s": round(float(info["format"]["duration"]), 3),
        "true_peak_dbtp": peak,
        "integrated_lufs": lufs,
        "engine_settings": {},
        "reviewed": {"technical": False, "language": False, "reviewer": None},
    }
    existing = next((t for t in scene["takes"] if t.get("file") == rel), None)
    if existing:
        take["engine_settings"] = existing.get("engine_settings", {})
        take["reviewed"] = existing.get("reviewed", take["reviewed"])
        scene["takes"][scene["takes"].index(existing)] = take
    else:
        scene["takes"] = [t for t in scene["takes"] if t.get("sha256")] + [take]
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    flags = []
    if peak is not None and peak > -1.0:
        flags.append(f"peak {peak} dBFS is above -1 (clipping risk)")
    if take["sample_rate_hz"] != 48000:
        flags.append(f"sample rate {take['sample_rate_hz']} Hz, master target is 48000")
    if bits and bits < 24:
        flags.append(f"bit depth {bits}, master target is 24")
    print(json.dumps(take, ensure_ascii=False, indent=2))
    for f in flags:
        print("FLAG:", f)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
