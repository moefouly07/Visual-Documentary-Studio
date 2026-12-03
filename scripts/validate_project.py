from __future__ import annotations
import ast
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
errors: list[str] = []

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

for rel in (
    "tests/tubba-style-shot/blender/scene.py",
    "tests/tubba-style-shot/preview/render_vtk_preview.py",
):
    source = (ROOT / rel).read_text(encoding="utf-8")
    ast.parse(source, filename=rel)

shot = json.loads((ROOT / "tests/tubba-style-shot/shot.json").read_text(encoding="utf-8"))
require(shot["audio"] == "PROHIBITED — silent video only", "test shot must explicitly prohibit audio")
require((ROOT / "tests/tubba-style-shot/preview/output/style-study-schematic.svg").exists(),
        "public style schematic is missing")

video = ROOT / "tests/tubba-style-shot/preview/output/tubba_style_test_proxy.mp4"
if video.exists() and shutil.which("ffprobe"):
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,codec_name,width,height,r_frame_rate",
        "-of", "json", str(video)
    ], text=True)
    info = json.loads(raw)
    streams = info.get("streams", [])
    require(len(streams) == 1, f"proxy must contain exactly one stream, got {len(streams)}")
    require(streams[0].get("codec_type") == "video", "proxy must be video-only")
    require((streams[0].get("width"), streams[0].get("height")) == (540, 960), "unexpected proxy resolution")
    require(streams[0].get("r_frame_rate") == "30/1", "unexpected proxy fps")
else:
    print("SKIP: rendered MP4 is not included in this source-focused repository snapshot; media QA is recorded in the local package.")

if errors:
    for error in errors:
        print("FAIL:", error)
    raise SystemExit(1)
print(f"PASS: {len(skills)} skills, scope config, JSON, Python syntax, and public visual schematic checks")
