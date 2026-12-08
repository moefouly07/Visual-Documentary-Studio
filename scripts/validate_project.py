from __future__ import annotations
import argparse
import ast
import json
import shutil
import subprocess
from pathlib import Path

from audio_lib import check_manifest

ROOT = Path(__file__).resolve().parents[1]
errors: list[str] = []

parser = argparse.ArgumentParser()
parser.add_argument("--video", help="rendered MP4 to verify (fails if it is missing)")
parser.add_argument("--stage", choices=("picture", "final"), default="final",
                    help="picture: an intermediate render before audio is added (no audio stream expected); "
                         "final: a delivery file with exactly one AAC audio stream")
parser.add_argument("--scale", type=int, default=100, help="resolution percentage used for the render")
args = parser.parse_args()

def require(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)

config = json.loads((ROOT / "project/config.json").read_text(encoding="utf-8"))
MODES = ("FULL_AUDIOVISUAL", "VISUAL_WITH_VOICEOVER")
require(tuple(config.get("production_modes", ())) == MODES, f"production_modes must be {MODES}")
require(config.get("default_mode") == "FULL_AUDIOVISUAL", "default_mode must be FULL_AUDIOVISUAL")
audio = config.get("audio", {})
require(audio.get("enabled") is True, "audio.enabled must be true")
for key in ("approved_text_required_before_generation", "external_upload_requires_permission",
            "voice_cloning_requires_documented_consent"):
    require(audio.get(key) is True, f"audio.{key} must be true")
require(audio.get("commit_audio_files_to_public_repo") is False, "audio files must not be committed")

AUDIO_FILES = ("*.wav", "*.m4a", "*.mp3", "*.flac", "*.aac", "*.ogg")
tracked = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True).stdout.split("\0")
for name in tracked:
    if name and any(Path(name).match(p) for p in AUDIO_FILES):
        errors.append(f"audio file must not be committed: {name}")

# Audio layer: profiles, pronunciation, manifests
AUDIO_DIR = ROOT / "audio"
profile = json.loads((AUDIO_DIR / "profiles/egyptian-narrator.json").read_text(encoding="utf-8"))
require(profile.get("engine") == config.get("audio", {}).get("voice_engine"), "narrator profile engine must match audio.voice_engine in config")
require(profile.get("voice", {}).get("type") == "generated", "narrator voice must be a generated voice")
require(profile.get("voice", {}).get("real_person_imitated") is False, "narrator must not imitate a real person")
for variant in ("neutral", "documentary", "emotional", "suspense", "conversational"):
    require(variant in profile.get("performance_variants", {}), f"narrator profile is missing variant: {variant}")
pron = json.loads((AUDIO_DIR / "pronunciation.json").read_text(encoding="utf-8"))
require(isinstance(pron.get("entries"), list), "pronunciation.json needs an entries list")
lic = audio.get("voice_engine_license", {})
require(lic.get("status") in ("pending_evidence", "verified"), "voice_engine_license.status must be pending_evidence or verified")
if lic.get("status") == "verified":
    for key in ("terms_version", "terms_retrieved_on", "plan"):
        require(bool(lic.get(key)), f"verified license needs {key}")
    require(bool(lic.get("terms_url") or lic.get("evidence_file")), "verified license needs terms_url or evidence_file")
for manifest_path in sorted((AUDIO_DIR / "manifests").glob("*.json")):
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    errors.extend(check_manifest(manifest, str(manifest_path.relative_to(ROOT)), MODES, pron, lic.get("status", "")))

skills = sorted((ROOT / ".agents/skills").glob("*/SKILL.md"))
REQUIRED_SKILLS = {"visual-director", "reference-look-analysis", "blender-3d-animation", "comfyui-video-generation",
                   "motion-graphics", "video-editing", "visual-qa", "asset-provenance", "voiceover-direction",
                   "voice-production", "audio-post-production", "audio-qa"}
missing = REQUIRED_SKILLS - {s.parent.name for s in skills}
require(not missing, f"missing skills: {sorted(missing)}")
for skill in skills:
    content = skill.read_text(encoding="utf-8")
    require(content.startswith("---\nname:"), f"missing Agent Skill YAML frontmatter: {skill.relative_to(ROOT)}")

for rel in ("blender/scene.py", "blender/layout.py", "test_layout.py"):
    path = ROOT / "tests/tubba-style-shot" / rel
    ast.parse(path.read_text(encoding="utf-8"), filename=str(path))

shot = json.loads((ROOT / "tests/tubba-style-shot/shot.json").read_text(encoding="utf-8"))
require(shot.get("mode") in MODES, f"test shot needs a mode from {MODES}")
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
        kinds = [x.get("codec_type") for x in streams]
        videos = [x for x in streams if x.get("codec_type") == "video"]
        audios = [x for x in streams if x.get("codec_type") == "audio"]
        require(len(videos) == 1 and len(streams) == len(videos) + len(audios), f"expected one video stream, got {kinds}")
        if args.stage == "picture":
            require(not audios, f"a picture-stage render must have no audio stream yet, got {kinds}")
        else:
            require(len(audios) == 1 and audios[0].get("codec_name") == "aac", f"expected one AAC audio stream, got {kinds}")
        if len(videos) == 1:
            v = videos[0]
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
print(f"PASS: {len(skills)} skills, mode and audio-governance config, audio profile and manifests, JSON and Python syntax ({checked})")
