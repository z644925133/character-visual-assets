"""Offline checks with known geometry."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image, ImageDraw

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "compare_silhouette.py"


class OutlineTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def fixture(self, name, scale=1, offset=0, light=False):
        fg, bg = (230, 15) if light else (25, 240)
        image = Image.new("L", (80 * scale, 100 * scale), bg)
        draw = ImageDraw.Draw(image)
        draw.rectangle((30 * scale, 0, 50 * scale - 1, 100 * scale - 1), fill=fg)
        draw.rectangle(((20 - offset) * scale, 20 * scale, (60 + offset) * scale - 1, 40 * scale - 1), fill=fg)
        path = self.folder / name
        image.save(path)
        return path

    def run_tool(self, a, b, *args, ok=True):
        r = subprocess.run([sys.executable, "-X", "utf8", str(SCRIPT), str(a), str(b), *args],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(r.returncode == 0, ok, r.stderr)
        if ok:
            return json.loads(r.stdout)
        self.assertFalse(r.stdout)

    def test_scaled_boxes(self):
        a = self.fixture("a.png")
        b = self.fixture("b.png", 2)
        result = self.run_tool(a, b, "--box", "10", "0", "70", "100", "--after-box",
                               "20", "0", "140", "200", "--band", ".22", ".38")
        self.assertEqual(result["before"]["pixels"], 40)
        self.assertEqual(result["after"]["pixels"], 80)
        self.assertEqual(result["delta_pp"], 0)

    def test_profile_sign(self):
        a = self.fixture("a.png")
        b = self.fixture("b.png", offset=4)
        for edge in ("left", "right"):
            with self.subTest(edge=edge):
                result = self.run_tool(a, b, "--band", ".2", ".4", "--edge", edge, "--baseline", ".6", ".7")
                self.assertEqual(result["before"]["pixels"], 10)
                self.assertEqual(result["delta_pp"], 4)
                self.assertEqual(self.run_tool(b, a, "--band", ".2", ".4", "--edge", edge,
                                               "--baseline", ".6", ".7")["delta_pp"], -4)

    def test_light_foreground(self):
        a = self.fixture("a.png", light=True)
        result = self.run_tool(a, a, "--band", ".6", ".7", "--light", "--cutoff", "130")
        self.assertEqual(result["before"]["ratio"], .2)

    def test_invalid_geometry(self):
        a = self.fixture("a.png")
        for flags in ("--band .5 .5", "--band .7 .71", "--band 0 1.1", "--band .2 .4 --edge left",
                      "--band .4 .6 --edge right --baseline .5 .8", "--band .1 .2 --cutoff 256",
                      "--band .2 .4 --box 0 0 81 80", "--band .2 .4 --box 22 0 72 100",
                      "--band .2 .4 --baseline .5 .6"):
            with self.subTest(flags=flags):
                self.run_tool(a, a, *flags.split(), ok=False)

    def test_unreliable_edges(self):
        a = self.fixture("a.png")
        b = self.folder / "b.png"
        for background in ("white", (0, 0, 0, 0)):
            Image.new("RGBA", (80, 100), background).save(b)
            self.run_tool(a, b, "--band", ".2", ".4", ok=False)
        with Image.open(a) as image:
            ImageDraw.Draw(image).line((5, 0, 5, 99), fill=0)
            image.save(b)
        self.run_tool(a, b, "--band", ".2", ".4", ok=False)
        self.run_tool(a, self.folder / "missing.png", "--band", ".2", ".4", ok=False)


if __name__ == "__main__":
    unittest.main()
