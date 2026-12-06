"""Record the owner's approval of the narration text for one scene.

Usage: python scripts/approve_text.py <manifest> <scene-id> <text-file> --by NAME

The text file lives under audio/scripts/ (kept out of the public repo by default). The approval stores the
version and a SHA-256 of the normalized text. Changing the text later means approving again, which bumps the
version, makes older takes stale and clears the selected take. By approving, the owner confirms that every
name and foreign term in the text is listed in audio/pronunciation.json.
"""
from __future__ import annotations
import argparse
import sys
from pathlib import Path

from audio_lib import ROOT, AudioError, inside, load_json, now_utc, save_json, text_sha256


def run(manifest_path: Path, scene_id: str, text_file: Path, by: str) -> int:
    manifest = load_json(manifest_path)
    scene = next((s for s in manifest["scenes"] if s["id"] == scene_id), None)
    if scene is None:
        raise AudioError(f"scene not found in manifest: {scene_id}")
    if not text_file.is_file() or not inside(text_file, ROOT / "audio/scripts"):
        raise AudioError("the text file must exist under audio/scripts/")
    digest = text_sha256(text_file)
    text = scene["text"]
    if text.get("approved") and text.get("content_sha256") == digest:
        print("text already approved at this version; nothing changed")
        return 0
    changed = bool(text.get("content_sha256"))
    text.update(version=(text.get("version", 0) + 1) if changed else 1, approved=True, approved_by=by,
                approved_at=now_utc(), content_sha256=digest,
                source=text_file.resolve().relative_to((ROOT / "audio").resolve()).as_posix())
    if changed:
        stale = [t["file"] for t in scene["takes"] if t.get("sha256")]
        scene["selected_take"] = None
        if stale:
            print("NOTICE: text changed; these takes are now stale and the selection was cleared:", ", ".join(stale))
    save_json(manifest_path, manifest)
    print(f"approved {scene_id} text version {text['version']} sha256 {digest[:12]}…")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest", type=Path)
    ap.add_argument("scene")
    ap.add_argument("text_file", type=Path)
    ap.add_argument("--by", required=True, help="name of the person approving the text")
    a = ap.parse_args()
    try:
        sys.exit(run(a.manifest, a.scene, a.text_file, a.by))
    except AudioError as e:
        print(f"ERROR: {e}")
        sys.exit(1)
