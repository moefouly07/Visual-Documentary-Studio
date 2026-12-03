from __future__ import annotations
import argparse
import ast
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
errors: list[str] = []

parser = argparse.ArgumentParser()
parser.add_argument("--video", help="rendered MP4 to verify (fails if it is missing)")
parser.add_argument("--scale", type=int, default=100, help="resolution percentage used for the render")
args = parser.parse_args()

def require(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)

config = json.loads((ROOT / "project/config.json").read_text(encoding="utf-8"))
for key in (
    "audio_enabled", "narration_enabled", "dialogue_generation_enabled", "tts_enabled",
    "voice_generation_enabled", "music_generation_enabled", "sound_effect_generation_enabled"
):
    require(config["output"].get(key) is False, f"project output.{key} must remain false")
require(config["output"].get("silent_video_export_required") is True, "silent export must be required")

skills = sorted((ROOT / ".agents/skills").glob("*/SKILL.md"))
require(len(skills) >= 8, f"expected at least 8 skills, found {len(skills)}")
for skill in skills:
    content = skill.read_text(encoding="utf-8")
    require(content.startswith("---\nname:"), f"missing Agent Skill YAML frontmatter: {skill.relative_to(ROOT)}")

for rel in ("blender/scene.py", "blender/layout.py", "test_layout.py"):
    path = ROOT / "tests/tubba-style-shot" / rel
    ast.parse(path.read_text(encoding="utf-8"), filename=str(path))

shot = json.loads((ROOT / "tests/tubba-style-shot/shot.json").read_text(encoding="utf-8"))
require(shot["audio"] == "PROHIBITED — silent video only", "test shot must explicitly prohibit audio")
require((ROOT / "tests/tubba-style-shot/preview/output/style-study-schematic.svg").exists(),
        "public style schematic is missing")

if args.video:
    video = Path(args.video)
    if not video.is_file():
        errors.append(f"video not found: {video}")
    elif not shutil.which("ffprobe"):
        errors.append("ffprobe is required to verify a video")
    else:
        raw = subprocess.check_output([
            "ffprobe", "-v", "error", "-count_frames", "-show_entries",
            "stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_frames",
            "-of", "json", str(video)
        ], text=True)
        streams = json.loads(raw).get("streams", [])
        require(len(streams) == 1 and streams[0].get("codec_type") == "video",
                f"expected one video stream and no audio, got {[x.get('codec_type') for x in streams]}")
        if streams and streams[0].get("codec_type") == "video":
            v = streams[0]
            size = tuple(n * args.scale // 100 for n in shot["resolution"])
            require((v.get("width"), v.get("height")) == size, f"unexpected resolution, wanted {size}")
            require(v.get("codec_name") == "h264", "video codec must be h264")
            require(v.get("r_frame_rate") == f"{shot['fps']}/1", "unexpected fps")
            frames = shot["fps"] * shot["duration_seconds"]
            require(v.get("nb_read_frames") == str(frames), f"expected {frames} frames")

if errors:
    for error in errors:
        print("FAIL:", error)
    raise SystemExit(1)
checked = "including the rendered video" if args.video else "static checks only; no render verified"
print(f"PASS: {len(skills)} skills, scope config, JSON and Python syntax ({checked})")
