"""Record a review of a registered take, and optionally select it for the edit.

Usage: python scripts/review_take.py <manifest> <scene-id> <file> [--technical-by NAME] [--language-by NAME] [--select]

--technical-by: files, timing, clipping, noise, silence (Claude or the owner).
--language-by:  dialect, pronunciation, names and emotion; this is the owner's listening judgment.
--select:       allowed only when both reviews are recorded for the current file, the take was made from the
                approved text version, and no name in the text still lacks an approved pronunciation.
If the file on disk no longer matches the registered checksum the review is refused: register it again first.
"""
from __future__ import annotations
import argparse
import sys
from pathlib import Path

from audio_lib import ROOT, AudioError, file_sha256, load_json, normalize_text, now_utc, pending_names, save_json


def run(a: argparse.Namespace) -> int:
    manifest = load_json(a.manifest)
    scene = next((s for s in manifest["scenes"] if s["id"] == a.scene), None)
    if scene is None:
        raise AudioError(f"scene not found in manifest: {a.scene}")
    try:
        rel = a.file.resolve().relative_to((ROOT / "audio").resolve()).as_posix()
    except ValueError:
        rel = a.file.as_posix()  # already manifest-relative, e.g. voiceover/scene-001/take-001.wav
    take = next((t for t in scene["takes"] if t.get("file") == rel and t.get("sha256")), None)
    if take is None:
        raise AudioError("take is not registered; run scripts/register_take.py first")
    path = ROOT / "audio" / rel
    if path.is_file() and file_sha256(path) != take["sha256"]:
        raise AudioError("the file changed since it was registered; register it again before reviewing")
    rev = take["reviewed"]
    if a.technical_by:
        rev.update(technical=True, technical_by=a.technical_by, technical_at=now_utc())
    if a.language_by:
        rev.update(language=True, language_by=a.language_by, language_at=now_utc())
    rev["sha256_at_review"] = take["sha256"]
    if a.select:
        text = scene["text"]
        if not (rev.get("technical") and rev.get("language")):
            raise AudioError("both the technical and the language review are required before selecting a take")
        if take.get("text_sha256") != text.get("content_sha256") or take.get("text_version") != text.get("version"):
            raise AudioError("this take was made from an older text version; generate and register a new take")
        src = ROOT / "audio" / text.get("source", "")
        if src.is_file():
            names = pending_names(normalize_text(src.read_text(encoding="utf-8")),
                                  load_json(ROOT / "audio/pronunciation.json"))
            if names:
                raise AudioError("names without approved pronunciation: " + ", ".join(names))
        scene["selected_take"] = rel
    save_json(a.manifest, manifest)
    print(f"reviewed {rel}: technical={rev.get('technical')} language={rev.get('language')} selected={scene.get('selected_take') == rel}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest", type=Path)
    ap.add_argument("scene")
    ap.add_argument("file", type=Path)
    ap.add_argument("--technical-by")
    ap.add_argument("--language-by")
    ap.add_argument("--select", action="store_true")
    try:
        sys.exit(run(ap.parse_args()))
    except AudioError as e:
        print(f"ERROR: {e}")
        sys.exit(1)
