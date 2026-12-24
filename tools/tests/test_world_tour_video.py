"""Small data-only tests; no media devices are opened."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from tools import world_tour_video as video


class TestTourVideo(unittest.TestCase):
    def test_log_and_frame_agree(self):
        for log in ("PASS movie shots=3 lap=0.1 recoveries=0", "PASS frames=3"):
            video.match_capture(log, 3)
        for log in ("PASS movie shots=4", "FAILED shots=3", "ERROR: bad\nPASS movie shots=3",
                    "PASS movie shots=3 recoveries=1", "PASS movie shots=30"):
            with self.subTest(log=log), self.assertRaises(ValueError):
                video.match_capture(log, 3)

    def test_fx_sync_and_truncation(self):
        # No wind or boost. A 1s finish cue starts one tick before the last frame ends.
        rows = "0\t0.79\t\n" * 5 + "0\t0.79\tfinish\n"
        with patch.object(Path, "read_text", return_value=rows), \
             patch.object(video, "read_pcm", return_value=np.ones(16000)):
            mix, cues = video.mix_fx(Path("stub"), 3)
            self.assertEqual(len(mix), 4800)
            self.assertEqual(cues, {"finish": 1})
            self.assertFalse(mix[:4000].any())
            self.assertTrue(mix[4000:].all())
            with self.assertRaises(ValueError):
                video.mix_fx(Path("stub"), 4)

    def test_reject_bad_fx_rows(self):
        for row in ("-1\t0.8\t", "nan\t1\t", "0\t0\t", "0\t1\t../../x", "0\t1"):
            with self.subTest(row=row), patch.object(Path, "read_text", return_value=row + "\n" + row):
                with self.assertRaises(ValueError):
                    video.mix_fx(Path("stub"), 1)

    def test_stereo_events_and_exact_frame_clock(self):
        folder = Path(__file__).parent
        with TemporaryDirectory(dir=folder) as root:
            root = Path(root)
            frames = 3
            data = np.zeros((2*frames*video.TICK, 2), dtype="<f4")
            data[20] = (0.3, 0.6)
            pcm = root / "fx-stereo.f32"
            events = root / "fx-events.txt"
            data.tofile(pcm)
            events.write_text("count\n\ngo,boost\n\ngate\nfinish\n")
            result, cues = video.mix_fx(root, frames)
            np.testing.assert_array_equal(result, data)
            self.assertEqual(cues, {"count": 1, "go": 1, "boost": 1, "gate": 1, "finish": 1})
            for file in (data[:-1], data*np.nan, data*0):
                file.tofile(pcm)
                with self.assertRaises(ValueError):
                    video.mix_fx(root, frames)
            data.tofile(pcm)
            for bad in ("count\n", "../go\n"*6, "boost!\n"*6):
                events.write_text(bad)
                with self.assertRaises(ValueError):
                    video.mix_fx(root, frames)

    def test_frame_metrics(self):
        avg, contrast = np.full(60, 120.), np.full(60, 23.)
        change = np.full(59, 6.)
        change[3:6] = 0
        metrics = video.frame_metrics(avg, contrast, change)
        self.assertEqual(metrics["unchanged_pairs"], 3)
        self.assertEqual(metrics["longest_still_pairs"], 3)
        with self.assertRaises(ValueError):
            video.frame_metrics(avg, contrast, np.zeros_like(change))
        avg[3:14] = 0
        with self.assertRaises(ValueError):
            video.frame_metrics(avg, contrast, change)

    def test_audio_metrics(self):
        good = np.array([0., 0.05, 0.05, 0.05, 0.])
        self.assertEqual(video.audio_metrics(0.5, good)["silent_half_seconds"], 2)
        for peak, window in ((1.1, good), (np.nan, good), (0., good), (0.4, np.zeros(5)),
                             (0.5, np.array([0.1, 0.1, 0., 0.1, 0.1]))):
            with self.assertRaises(ValueError):
                video.audio_metrics(peak, window)
