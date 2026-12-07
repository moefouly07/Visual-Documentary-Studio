"""Technical audio QA for a voice take, a mix master or a delivered video.

Usage: python scripts/audio_qa.py <file> [--profile take|delivery] [--match-video] [--json]

take      voice take: true peak at or below -1 dBTP, 48 kHz preferred, head/tail silence reasonable.
delivery  final mix or video: integrated loudness -16 LUFS +/- 1, true peak at or below -1 dBTP,
          one audio stream, and (with --match-video) audio and video durations within 0.1 s.
Exit code 1 if any FAIL. WARN items need a person's attention. This checks the file, not the performance:
dialect, pronunciation, emotion and music taste are judged by listening.
"""
from __future__ import annotations
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from audio_lib import AudioError, measure


def silences(path: Path, noise_db: float) -> list[tuple[float, float | None]]:
    run = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-vn", "-af", f"silencedetect=n={noise_db}dB:d=0.3",
                          "-f", "null", "-"], capture_output=True, text=True)
    if run.returncode != 0:
        raise AudioError(f"silence detection failed: {run.stderr.strip()[-200:]}")
    found: list[tuple[float, float | None]] = []
    for line in run.stderr.splitlines():
        start = re.search(r"silence_start:\s*(-?[\d.]+)", line)
        end = re.search(r"silence_end:\s*(-?[\d.]+)", line)
        if start:
            found.append((max(0.0, float(start.group(1))), None))
        elif end and found:
            found[-1] = (found[-1][0], float(end.group(1)))
    return found


def stream_durations(path: Path) -> dict[str, float]:
    raw = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration", "-of", "json", str(path)],
                         capture_output=True, text=True)
    out: dict[str, float] = {}
    for s in json.loads(raw.stdout or "{}").get("streams", []):
        if s.get("duration"):
            out.setdefault(s["codec_type"], float(s["duration"]))
    return out


def audio_stream_count(path: Path) -> int:
    raw = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "json",
                          str(path)], capture_output=True, text=True)
    return len(json.loads(raw.stdout or "{}").get("streams", []))


def run(a: argparse.Namespace) -> tuple[dict, list[str], list[str]]:
    fails: list[str] = []
    warns: list[str] = []
    info = measure(a.file)
    report: dict = {"file": a.file.name, "profile": a.profile, **info}
    if info["true_peak_dbtp"] > -1.0:
        fails.append(f"true peak {info['true_peak_dbtp']} dBFS is above -1 (clipping risk)")
    if a.profile == "delivery":
        if abs(info["integrated_lufs"] - (-16.0)) > 1.0:
            fails.append(f"integrated loudness {info['integrated_lufs']} LUFS is outside -16 +/- 1")
        n = audio_stream_count(a.file)
        if n != 1:
            fails.append(f"expected exactly one audio stream, found {n}")
        if info["sample_rate_hz"] != 48000:
            fails.append(f"delivery sample rate is {info['sample_rate_hz']} Hz, expected 48000")
    else:
        if info["sample_rate_hz"] != 48000:
            warns.append(f"sample rate {info['sample_rate_hz']} Hz (master target is 48000); record it as a limitation")
        if info["codec"] not in ("pcm_s24le", "pcm_s16le", "pcm_f32le", "flac"):
            warns.append(f"codec {info['codec']} is lossy; keep it as the master of record and note the limitation")
        elif info["bit_depth"] and info["bit_depth"] < 24:
            warns.append(f"bit depth {info['bit_depth']} (master target is 24)")
    dur = info["duration_s"]
    gaps = silences(a.file, -50.0)
    report["silences"] = [{"start_s": round(s, 2), "end_s": None if e is None else round(e, 2)} for s, e in gaps]
    if gaps and gaps[0][0] < 0.05:
        lead = (gaps[0][1] if gaps[0][1] is not None else dur) - gaps[0][0]
        report["leading_silence_s"] = round(lead, 2)
        if lead > 0.6:
            warns.append(f"leading silence {lead:.2f} s (trim to 0.2-0.5 s)")
    if gaps and (gaps[-1][1] is None or gaps[-1][1] >= dur - 0.05):
        tail = dur - gaps[-1][0]
        report["trailing_silence_s"] = round(tail, 2)
        if tail > 0.8:
            warns.append(f"trailing silence {tail:.2f} s (trim to 0.2-0.5 s)")
    for s, e in gaps:
        if e is not None and s > 0.05 and e < dur - 0.05 and e - s > 1.5:
            warns.append(f"long silence inside the audio: {s:.2f}-{e:.2f} s (intended pause?)")
    if a.match_video:
        d = stream_durations(a.file)
        if "video" not in d or "audio" not in d:
            fails.append("--match-video needs a file with both a video and an audio stream")
        else:
            report["video_s"], report["audio_s"] = round(d["video"], 3), round(d["audio"], 3)
            if abs(d["video"] - d["audio"]) > 0.1:
                fails.append(f"audio ({d['audio']:.2f} s) and video ({d['video']:.2f} s) durations differ by more than 0.1 s")
    return report, fails, warns


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    ap.add_argument("--profile", choices=("take", "delivery"), default="take")
    ap.add_argument("--match-video", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        rep, f, w = run(args)
    except AudioError as e:
        print(f"ERROR: {e}")
        sys.exit(1)
    rep.update(fail=f, warn=w, result="FAIL" if f else "PASS")
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print(json.dumps({k: v for k, v in rep.items() if k not in ("fail", "warn")}, ensure_ascii=False, indent=2))
        for x in f:
            print("FAIL:", x)
        for x in w:
            print("WARN:", x)
        print(rep["result"])
    sys.exit(1 if f else 0)
