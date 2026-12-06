"""Tests for the take-registration tools. Needs ffmpeg and ffprobe (installed in CI)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / "scripts"
sys.path.insert(0, str(SCRIPTS))
import audio_lib  # noqa: E402

MODES = ("FULL_AUDIOVISUAL", "VISUAL_WITH_VOICEOVER", "SILENT_VISUAL")
HAVE_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg and ffprobe are required")
class AudioTools(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        a = self.tmp / "audio"
        for d in ("profiles", "manifests", "voiceover/scene-001", "scripts"):
            (a / d).mkdir(parents=True)
        shutil.copy(REPO / "audio/profiles/egyptian-narrator.json", a / "profiles")
        self.pron = {"entries": [{"written": "معهد المعادي", "spoken": None, "status": "pending"}]}
        (a / "pronunciation.json").write_text(json.dumps(self.pron, ensure_ascii=False), encoding="utf-8")
        self.manifest = a / "manifests/ep.json"
        shutil.copy(REPO / "audio/manifests/episode-template.json", self.manifest)
        self.text = a / "scripts/scene-001.txt"
        self.text.write_text("فاكر الأيام الحلوة؟\n", encoding="utf-8")
        self.take = a / "voiceover/scene-001/take-001.wav"
        self.tone(self.take, 220)
        self.env = {**os.environ, "STUDIO_ROOT": str(self.tmp)}

    def tone(self, path, freq):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                        f"sine=frequency={freq}:duration=2:sample_rate=48000", "-c:a", "pcm_s24le", str(path)], check=True)

    def run_tool(self, name, *args):
        p = subprocess.run([sys.executable, str(SCRIPTS / name), *map(str, args)], env=self.env,
                           capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr

    def data(self):
        return json.loads(self.manifest.read_text(encoding="utf-8"))

    def approve(self):
        code, out = self.run_tool("approve_text.py", self.manifest, "scene-001", self.text, "--by", "owner")
        self.assertEqual(code, 0, out)

    def register(self, path=None):
        return self.run_tool("register_take.py", self.manifest, "scene-001", path or self.take)

    def check(self):
        return audio_lib.check_manifest(self.data(), "ep", MODES, self.pron, audio_root=self.tmp / "audio")

    def full_review(self, select=True):
        args = ["--technical-by", "claude", "--language-by", "owner"] + (["--select"] if select else [])
        return self.run_tool("review_take.py", self.manifest, "scene-001", self.take, *args)

    def test_refuses_take_for_unapproved_text(self):
        code, out = self.register()
        self.assertNotEqual(code, 0)
        self.assertIn("not approved", out)
        self.assertEqual(self.data()["scenes"][0]["takes"], [])

    def test_register_binds_take_to_text_and_records_engine_data(self):
        self.approve()
        code, out = self.register()
        self.assertEqual(code, 0, out)
        scene = self.data()["scenes"][0]
        take = scene["takes"][0]
        self.assertEqual(take["text_sha256"], scene["text"]["content_sha256"])
        self.assertEqual(take["text_version"], 1)
        self.assertEqual(take["engine"]["model_version"], "unavailable")
        self.assertEqual(take["engine"]["voice_id"], "unavailable")
        self.assertEqual(take["file"], "voiceover/scene-001/take-001.wav")
        self.assertEqual(self.check(), [])

    def test_text_changed_after_approval_blocks_registration(self):
        self.approve()
        self.text.write_text("نص مختلف تمامًا\n", encoding="utf-8")
        code, out = self.register()
        self.assertNotEqual(code, 0)
        self.assertIn("changed after approval", out)

    def test_reapproving_changed_text_makes_takes_stale_and_clears_selection(self):
        self.approve()
        self.register()
        self.run_tool("review_take.py", self.manifest, "scene-001", self.take, "--technical-by", "c",
                      "--language-by", "o", "--select")
        self.text.write_text("نص جديد\n", encoding="utf-8")
        self.approve()
        scene = self.data()["scenes"][0]
        self.assertEqual(scene["text"]["version"], 2)
        self.assertIsNone(scene["selected_take"])
        code, out = self.run_tool("review_take.py", self.manifest, "scene-001", self.take, "--select",
                                  "--technical-by", "c", "--language-by", "o")
        self.assertNotEqual(code, 0)
        self.assertIn("older text version", out)

    def test_replacing_file_with_same_name_clears_review_and_selection(self):
        self.approve()
        self.register()
        code, out = self.full_review()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.data()["scenes"][0]["selected_take"], "voiceover/scene-001/take-001.wav")
        self.tone(self.take, 440)
        code, out = self.register()
        self.assertEqual(code, 0, out)
        scene = self.data()["scenes"][0]
        self.assertFalse(scene["takes"][0]["reviewed"]["technical"])
        self.assertFalse(scene["takes"][0]["reviewed"]["language"])
        self.assertIsNone(scene["selected_take"])

    def test_reviewing_a_changed_unregistered_file_is_refused(self):
        self.approve()
        self.register()
        self.tone(self.take, 440)
        code, out = self.full_review(select=False)
        self.assertNotEqual(code, 0)
        self.assertIn("register it again", out)

    def test_selection_needs_both_reviews(self):
        self.approve()
        self.register()
        code, out = self.run_tool("review_take.py", self.manifest, "scene-001", self.take,
                                  "--technical-by", "claude", "--select")
        self.assertNotEqual(code, 0)
        self.assertIn("both", out)
        self.assertIsNone(self.data()["scenes"][0]["selected_take"])

    def test_validator_rejects_selected_take_without_reviews(self):
        self.approve()
        self.register()
        m = self.data()
        m["scenes"][0]["selected_take"] = "voiceover/scene-001/take-001.wav"
        self.manifest.write_text(json.dumps(m), encoding="utf-8")
        errs = "\n".join(self.check())
        self.assertIn("technical review", errs)
        self.assertIn("language review", errs)

    def test_validator_rejects_stale_review_after_file_change(self):
        self.approve()
        self.register()
        self.full_review()
        m = self.data()
        m["scenes"][0]["takes"][0]["sha256"] = "0" * 64
        self.manifest.write_text(json.dumps(m), encoding="utf-8")
        self.assertIn("stale", "\n".join(self.check()))

    def test_pending_pronunciation_blocks_selection_until_approved(self):
        self.text.write_text("فاكر معهد المعادي؟\n", encoding="utf-8")
        self.approve()
        self.register()
        code, out = self.full_review()
        self.assertNotEqual(code, 0)
        self.assertIn("معهد المعادي", out)
        self.pron["entries"][0].update(spoken="mo'ahad el-ma'adi", status="approved")
        (self.tmp / "audio/pronunciation.json").write_text(json.dumps(self.pron, ensure_ascii=False), encoding="utf-8")
        code, out = self.full_review()
        self.assertEqual(code, 0, out)

    def test_file_outside_voiceover_folder_is_refused(self):
        self.approve()
        outside = self.tmp / "elsewhere.wav"
        self.tone(outside, 220)
        code, out = self.register(outside)
        self.assertNotEqual(code, 0)
        self.assertEqual(self.data()["scenes"][0]["takes"], [])
        self.assertNotIn(str(self.tmp), self.manifest.read_text(encoding="utf-8"))

    def test_unreadable_audio_fails_without_writing(self):
        self.approve()
        self.take.write_bytes(b"not audio")
        before = self.manifest.read_text(encoding="utf-8")
        code, out = self.register()
        self.assertNotEqual(code, 0)
        self.assertEqual(self.manifest.read_text(encoding="utf-8"), before)

    def test_validator_blocks_final_video_without_verified_license(self):
        m = self.data()
        m["masters"]["final_video"] = "out/final.mp4"
        self.assertTrue(any("license" in e for e in audio_lib.check_manifest(
            m, "ep", MODES, self.pron, license_status="pending_evidence", audio_root=self.tmp / "audio")))
        self.assertFalse(any("license" in e for e in audio_lib.check_manifest(
            m, "ep", MODES, self.pron, license_status="verified", audio_root=self.tmp / "audio")))


if __name__ == "__main__":
    unittest.main()
