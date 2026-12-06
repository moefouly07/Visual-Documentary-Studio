"""Shared helpers for the audio layer: text hashing, file measurement, manifest checks."""
from __future__ import annotations
import hashlib
import json
import os
import re
import subprocess
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(os.environ.get("STUDIO_ROOT") or Path(__file__).resolve().parents[1])
UNAVAILABLE = "unavailable"
ENGINE_KEYS = ("name", "voice_id", "model_version", "settings", "seed")


class AudioError(Exception):
    """A problem the operator must fix; the message is shown as is."""


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def normalize_text(raw: str) -> str:
    text = unicodedata.normalize("NFC", raw.lstrip("\ufeff")).replace("\r\n", "\n").replace("\r", "\n")
    return "\n".join(line.rstrip() for line in text.split("\n")).strip("\n")


def text_sha256(path: Path) -> str:
    return hashlib.sha256(normalize_text(path.read_text(encoding="utf-8")).encode("utf-8")).hexdigest()


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def inside(path: Path, folder: Path) -> bool:
    try:
        path.resolve().relative_to(folder.resolve())
        return True
    except ValueError:
        return False


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def measure(path: Path) -> dict:
    """Format, duration, loudness and true peak from ffprobe and ffmpeg. Raises AudioError if anything is missing."""
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                            "stream=codec_name,sample_rate,bits_per_sample,bits_per_raw_sample,channels:format=duration",
                            "-of", "json", str(path)], capture_output=True, text=True)
    if probe.returncode != 0:
        raise AudioError(f"ffprobe failed on {path.name}: {probe.stderr.strip()[:200]}")
    data = json.loads(probe.stdout or "{}")
    if not data.get("streams"):
        raise AudioError(f"no audio stream in {path.name}")
    stream = data["streams"][0]
    run = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True)
    if run.returncode != 0:
        raise AudioError(f"ffmpeg loudness measurement failed on {path.name}: {run.stderr.strip()[-200:]}")
    summary = run.stderr.rsplit("Summary:", 1)[-1]
    lufs = re.search(r"I:\s+(-?[\d.]+)\s+LUFS", summary)
    peak = re.search(r"Peak:\s+(-?[\d.]+)\s+dBFS", summary)
    if not lufs or not peak:
        raise AudioError(f"could not read loudness or true peak for {path.name} (silent or too short?)")
    bits = int(stream.get("bits_per_raw_sample") or stream.get("bits_per_sample") or 0) or None
    return {
        "codec": stream.get("codec_name"),
        "sample_rate_hz": int(stream["sample_rate"]),
        "bit_depth": bits,
        "channels": stream.get("channels"),
        "duration_s": round(float(data["format"]["duration"]), 3),
        "true_peak_dbtp": float(peak.group(1)),
        "integrated_lufs": float(lufs.group(1)),
    }


def pending_names(text: str, pronunciation: dict) -> list[str]:
    """Names or terms in the text whose spoken form has not been approved by listening."""
    return [e["written"] for e in pronunciation.get("entries", [])
            if e.get("status") != "approved" and e.get("written") and e["written"] in text]


def check_manifest(manifest: dict, label: str, modes: tuple, pronunciation: dict,
                   license_status: str = "pending_evidence", audio_root: Path | None = None) -> list[str]:
    errs: list[str] = []
    audio_root = audio_root or ROOT / "audio"

    def err(msg: str) -> None:
        errs.append(f"{label}: {msg}")

    if manifest.get("mode") not in modes:
        err(f"mode must be one of {modes}")
    masters = manifest.get("masters", {})
    if masters.get("final_video") and license_status != "verified":
        err("final_video is set but the voice engine license evidence is not verified (config audio.voice_engine_license)")
    for scene in manifest.get("scenes", []):
        sid = scene.get("id", "?")
        text = scene.get("text", {})
        approved = text.get("approved") is True
        takes = [t for t in scene.get("takes", []) if t.get("sha256")]
        if takes and not approved:
            err(f"{sid}: takes exist but the text is not approved")
        if approved:
            for key in ("content_sha256", "approved_by", "approved_at", "version"):
                if not text.get(key):
                    err(f"{sid}: approved text needs {key}")
        for t in takes:
            f = t.get("file", "")
            if Path(f).is_absolute() or ".." in Path(f).parts or not f.startswith("voiceover/"):
                err(f"{sid}: take path must be relative and under voiceover/: {f}")
            engine = t.get("engine", {})
            for key in ENGINE_KEYS:
                if key not in engine:
                    err(f"{sid} {f}: engine.{key} must be recorded (use \"{UNAVAILABLE}\" if the engine does not expose it)")
            for key in ("text_version", "text_sha256"):
                if not t.get(key):
                    err(f"{sid} {f}: take is not bound to the approved text ({key} missing)")
            rev = t.get("reviewed", {})
            if (rev.get("technical") or rev.get("language")) and rev.get("sha256_at_review") != t.get("sha256"):
                err(f"{sid} {f}: review is stale; the file changed after it was reviewed")
        selected = scene.get("selected_take")
        if selected:
            take = next((t for t in takes if t.get("file") == selected), None)
            if take is None:
                err(f"{sid}: selected_take is not a registered take")
                continue
            rev = take.get("reviewed", {})
            for kind in ("technical", "language"):
                if rev.get(kind) is not True or not rev.get(f"{kind}_by") or not rev.get(f"{kind}_at"):
                    err(f"{sid}: selected take needs the {kind} review with reviewer and date")
            if rev.get("sha256_at_review") != take.get("sha256"):
                err(f"{sid}: selected take was changed after review")
            if take.get("text_sha256") != text.get("content_sha256") or take.get("text_version") != text.get("version"):
                err(f"{sid}: selected take was generated from a different text version than the approved one")
            src = text.get("source")
            if src and (audio_root / src).is_file():
                names = pending_names(normalize_text((audio_root / src).read_text(encoding="utf-8")), pronunciation)
                if names:
                    err(f"{sid}: selected take contains names without approved pronunciation: {', '.join(names)}")
    return errs
