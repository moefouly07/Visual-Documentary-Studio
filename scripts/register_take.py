"""Register a voice take: checksum, format, duration, loudness, true peak, engine data and the text it was made from.

Usage: python scripts/register_take.py <manifest> <scene-id> <file> [--voice-id ID] [--engine-version V]
                                       [--settings-json '{...}'] [--seed N]

The file must be under audio/voiceover/<scene-id>/. Registration fails (and changes nothing) when the scene text is
not approved, the text file no longer matches the approved hash, or loudness cannot be measured. If a file with the
same name is registered again with different content, its reviews are cleared and it is deselected.
Measurements describe the file, not the performance: dialect, pronunciation and emotion are judged by listening.
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

from audio_lib import ROOT, UNAVAILABLE, AudioError, file_sha256, inside, load_json, measure, save_json, text_sha256


def run(a: argparse.Namespace) -> int:
    manifest = load_json(a.manifest)
    scene = next((s for s in manifest["scenes"] if s["id"] == a.scene), None)
    if scene is None:
        raise AudioError(f"scene not found in manifest: {a.scene}")
    folder = ROOT / "audio/voiceover" / a.scene
    if not a.file.is_file() or not inside(a.file, folder):
        raise AudioError(f"the take must be an existing file under audio/voiceover/{a.scene}/")
    text = scene["text"]
    if not text.get("approved"):
        raise AudioError(f"text for {a.scene} is not approved; approve it before registering takes")
    source = ROOT / "audio" / text.get("source", "")
    if not text.get("source") or not source.is_file():
        raise AudioError("the approved text file is missing locally; keep it under audio/scripts/ so takes can be bound to it")
    if text_sha256(source) != text.get("content_sha256"):
        raise AudioError("the text file changed after approval; approve the new version first (scripts/approve_text.py)")
    info = measure(a.file)  # raises before anything is written
    rel = a.file.resolve().relative_to((ROOT / "audio").resolve()).as_posix()
    digest = file_sha256(a.file)
    profile_path = ROOT / "audio/profiles" / f"{manifest.get('voice_profile', '')}.json"
    profile = load_json(profile_path) if profile_path.is_file() else {}
    settings = json.loads(a.settings_json) if a.settings_json else UNAVAILABLE
    engine = {"name": profile.get("engine", UNAVAILABLE),
              "voice_id": a.voice_id or (profile.get("voice") or {}).get("engine_voice_id") or UNAVAILABLE,
              "model_version": a.engine_version or UNAVAILABLE, "settings": settings,
              "seed": a.seed if a.seed is not None else UNAVAILABLE}
    existing = next((t for t in scene["takes"] if t.get("file") == rel), None)
    reviewed = {"technical": False, "technical_by": None, "technical_at": None,
                "language": False, "language_by": None, "language_at": None, "sha256_at_review": None}
    if existing and existing.get("sha256") == digest:
        reviewed = existing.get("reviewed", reviewed)
        for key, new in engine.items():  # keep recorded engine data unless new data was given
            if new == UNAVAILABLE and existing.get("engine", {}).get(key, UNAVAILABLE) != UNAVAILABLE:
                engine[key] = existing["engine"][key]
    elif existing:
        print("NOTICE: file content changed since it was last registered; reviews cleared")
        if scene.get("selected_take") == rel:
            scene["selected_take"] = None
            print("NOTICE: this take was selected; the selection was cleared until it is reviewed again")
    take = {"file": rel, "sha256": digest, **info, "engine": engine,
            "text_version": text["version"], "text_sha256": text["content_sha256"], "reviewed": reviewed}
    kept = [t for t in scene["takes"] if t.get("sha256") and t.get("file") != rel]
    scene["takes"] = kept + [take]
    save_json(a.manifest, manifest)
    print(json.dumps(take, ensure_ascii=False, indent=2))
    if info["true_peak_dbtp"] > -1.0:
        print(f"FLAG: peak {info['true_peak_dbtp']} dBFS is above -1 (clipping risk)")
    if info["sample_rate_hz"] != 48000:
        print(f"FLAG: sample rate {info['sample_rate_hz']} Hz, master target is 48000")
    if info["bit_depth"] and info["bit_depth"] < 24:
        print(f"FLAG: bit depth {info['bit_depth']}, master target is 24")
    for key, value in engine.items():
        if value == UNAVAILABLE:
            print(f"NOTE: engine {key} recorded as unavailable")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest", type=Path)
    ap.add_argument("scene")
    ap.add_argument("file", type=Path)
    ap.add_argument("--voice-id")
    ap.add_argument("--engine-version")
    ap.add_argument("--settings-json")
    ap.add_argument("--seed", type=int)
    try:
        sys.exit(run(ap.parse_args()))
    except (AudioError, json.JSONDecodeError) as e:
        print(f"ERROR: {e}")
        sys.exit(1)
