"""Reconcile the 60p edit and all the camera and source references without AE."""
from pathlib import Path
import sys
import unittest

PM = Path(__file__).resolve().parents[1]/"projects"/"postmark"
sys.path.insert(0, str(PM))
import pmshot


class FrameGuide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = pmshot.Index()

    def test_timing(self):
        for spec in (1117, "f1117", "00:18:37", "18.62s", "0:18.62"):
            self.assertEqual(pmshot.parse(spec), 1117)
        for spec in ("18.62", "-1", "f15546", "01:00:60", "04:19:06", "0:60", "3h"):
            with self.assertRaises(ValueError):
                pmshot.parse(spec)
        self.assertEqual(pmshot.parse("4:19:05"), pmshot.STOP-1)
        self.assertEqual(self.index.at(84)["passes"], [])
        self.assertEqual(self.index.at(684)["passes"][0]["media_frame"], 84)
        self.assertEqual(self.index.at("00:18:37")["chapter_frame"], 159)
        self.assertTrue(self.index.at(15106)["passes"][0]["alpha"].endswith("_Alpha.mp4"))

    def test_every_frame(self):
        cameras, total, names = 0, 0, set()
        for frame in range(pmshot.STOP):
            r = self.index.at(frame)
            cameras += bool(r["camera"])
            self.assertEqual(sum(p["primary"] for p in r["passes"]), int(bool(r["camera"])))
            total += len(r["passes"])
            for p in r["passes"]:
                names.add(p["script"])
                self.assertGreaterEqual(p["media_frame"], 0)
        self.assertEqual(cameras, 9472)
        self.assertEqual(total, 14110)
        for name in names:
            self.assertTrue((PM/name).is_file(), name)

    def test_all_bookmarks(self):
        self.assertEqual(len(self.index.cues), 95)
        self.assertEqual(len(self.index.cuts), 131)
        self.assertEqual(len(self.index.plates), 22)
        for cue in self.index.cues:
            row = self.index.at(cue["master"])
            self.assertEqual(row["tc"],cue["tc"])
            self.assertEqual(row["chapter_frame"],int(cue["chapter_frame"]))
            self.assertEqual(row["cue"]["frames_from_cue"],0)
            file,line = row["entry"].split("#L")
            self.assertIn(row["function"], (PM/file).read_text("utf-8-sig").splitlines()[int(line)-1])
            for module in row["modules"]:
                self.assertTrue((PM/module).is_file())
            if cue["blender"]:
                self.assertEqual(row["passes"][0]["media_frame"],int(cue["media_frame"]))
                self.assertEqual(row["passes"][0]["scene_frame"],int(cue["blender_frame"]))
                self.assertEqual(row["camera"]["name"],cue["camera"])


if __name__ == "__main__":
    unittest.main()
