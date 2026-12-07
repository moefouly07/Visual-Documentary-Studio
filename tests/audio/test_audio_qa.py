"""Tests for scripts/audio_qa.py. Needs ffmpeg and ffprobe (installed in CI)."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts/audio_qa.py"
HAVE_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def ff(*args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *map(str, args)], check=True)


@unittest.skipUnless(HAVE_FFMPEG, "ffmpeg and ffprobe are required")
class AudioQA(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def qa(self, path, *args):
        p = subprocess.run([sys.executable, str(SCRIPT), str(path), *args], capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr

    def tone(self, name, dur=3, af="volume=6dB", extra=()):
        path = self.tmp / name
        ff("-f", "lavfi", "-i", f"sine=frequency=220:duration={dur}:sample_rate=48000", "-af", af, *extra, path)
        return path

    def test_clean_delivery_passes(self):
        code, out = self.qa(self.tone("ok.wav", extra=("-c:a", "pcm_s24le")), "--profile", "delivery")
        self.assertEqual(code, 0, out)

    def test_clipping_fails(self):
        code, out = self.qa(self.tone("hot.wav", 2, "volume=30dB", ("-c:a", "pcm_s24le")))
        self.assertEqual(code, 1)
        self.assertIn("true peak", out)

    def test_wrong_loudness_fails_delivery_but_not_take(self):
        quiet = self.tone("quiet.wav", 3, "volume=-10dB", ("-c:a", "pcm_s24le"))
        self.assertEqual(self.qa(quiet, "--profile", "delivery")[0], 1)
        self.assertEqual(self.qa(quiet, "--profile", "take")[0], 0)

    def test_long_leading_silence_warns(self):
        path = self.tone("lead.wav", 2, "volume=6dB,adelay=1500:all=1", ("-c:a", "pcm_s24le"))
        code, out = self.qa(path)
        self.assertEqual(code, 0, out)
        self.assertIn("leading silence", out)

    def test_audio_video_duration_mismatch_fails(self):
        video = self.tmp / "v.mp4"
        ff("-f", "lavfi", "-i", "color=c=black:s=320x240:d=4:r=24", "-f", "lavfi", "-i",
           "sine=frequency=220:duration=2:sample_rate=48000", "-af", "volume=10dB", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-ar", "48000", video)
        code, out = self.qa(video, "--profile", "delivery", "--match-video")
        self.assertEqual(code, 1)
        self.assertIn("durations differ", out)

    def test_unreadable_file_reports_error(self):
        bad = self.tmp / "bad.wav"
        bad.write_bytes(b"nope")
        code, out = self.qa(bad)
        self.assertEqual(code, 1)
        self.assertIn("ERROR", out)


if __name__ == "__main__":
    unittest.main()
