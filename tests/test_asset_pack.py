"""Offline regression tests using small synthetic files. No source artwork required."""
import csv
import hashlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "asset_pack.py"
INDEX = "00_asset_index.csv"
SUMMARY = "00_production_summary.md"


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.batch = self.work / "batch"
        self.batch.mkdir()
        self.index = self.batch / "index.csv"
        self.summary = self.batch / "summary.md"
        self.summary.write_bytes((ROOT / "templates" / "summary.md").read_bytes())
        self.out = self.work / "bundle.zip"
        self.header = (ROOT / "templates" / "index.csv").read_text(encoding="utf-8-sig").strip().split(",")
        self.rows = [
            ["A", "001", "approved", "design", "Front silhouette", "images/front.png"],
            ["A", "002", "pending", "001", "Three-quarter view and occlusion", "images/angle.png"],
        ]
        (self.batch / "images").mkdir()
        for n, row in enumerate(self.rows):
            Image.new("RGB", (8 + n, 10), (0, 20, 40)).save(self.batch / row[5])
        (self.batch / "ignore.txt").write_bytes(b"not part of the delivery")

    def command(self, *args, ok=True):
        result = subprocess.run([sys.executable, "-X", "utf8", str(SCRIPT), *map(str, args)],
                                capture_output=True, text=True, encoding="utf-8")
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(result.returncode == 0, ok, result.stderr)

    def build(self, ok=True):
        with self.index.open("w", encoding="utf-8", newline="") as file:
            csv.writer(file).writerows([self.header, *self.rows])
        self.command("build", self.index, self.summary, self.out, ok=ok)

    def test_round_trip(self):
        self.build()
        self.command("check", self.out)
        with zipfile.ZipFile(self.out) as archive:
            self.assertEqual(set(archive.namelist()), {INDEX, SUMMARY, *[r[5] for r in self.rows]})
            self.assertEqual(archive.read(SUMMARY), self.summary.read_bytes())
            data = io.StringIO(archive.read(INDEX).decode("utf-8-sig"))
            header, *rows = list(csv.reader(data))
            self.assertEqual(header, self.header + ["width_px", "height_px", "sha256"])
            self.assertEqual([r[:6] for r in rows], self.rows)
            for n, row in enumerate(rows):
                original = (self.batch / row[5]).read_bytes()
                self.assertEqual(archive.read(row[5]), original)
                self.assertEqual(row[6:], [str(8 + n), "10", hashlib.sha256(original).hexdigest()])

    def test_chinese_templates(self):
        folder = ROOT / "templates"
        self.header = (folder / "index.zh-CN.csv").read_text(encoding="utf-8-sig").strip().split(",")
        self.summary.write_bytes((folder / "summary.zh-CN.md").read_bytes())
        self.rows[0][2], self.rows[1][2] = "已确认", "待审"
        self.build()
        self.command("check", self.out)
        with zipfile.ZipFile(self.out) as archive:
            self.assertEqual(archive.read("00_制作总结.md"), self.summary.read_bytes())
            data = io.StringIO(archive.read("00_资产索引.csv").decode("utf-8-sig"))
            header, *rows = list(csv.reader(data))
            self.assertEqual(header, self.header + ["宽度 px", "高度 px", "SHA-256"])
            self.assertEqual([r[:6] for r in rows], self.rows)

    def wardrobe_round_trip(self, suffix, filename, states):
        folder = ROOT / "templates"
        self.header = (folder / f"wardrobe{suffix}.csv").read_text(encoding="utf-8-sig").strip().split(",")
        base = (folder / f"index{suffix}.csv").read_text(encoding="utf-8-sig").strip().split(",")
        self.assertEqual(self.header[:6], base)
        self.summary.write_bytes((folder / f"summary{suffix}.md").read_bytes())
        for i, row in enumerate(self.rows):
            row[2] = states[i]
            row.extend(["V", "front", "F", "B", "G", "direct", "pass",
                        "unverified, occlusion" if not i else "pass", "pass", "001" if i else ""])
        self.build()
        self.command("check", self.out)
        with zipfile.ZipFile(self.out) as z:
            data = io.StringIO(z.read(filename).decode("utf-8-sig"))
            reader = csv.reader(data)
            self.assertEqual(next(reader)[:-3], self.header)
            self.assertEqual([r[:-3] for r in reader], self.rows)

    def test_wardrobe_en(self):
        self.wardrobe_round_trip("", INDEX, ("revise", "pending"))

    def test_wardrobe_zh(self):
        self.wardrobe_round_trip(".zh-CN", "00_资产索引.csv", ("退修", "待审"))

    def test_reject_mixed_reserved_columns(self):
        self.header.append("角色")
        for row in self.rows:
            row.append("A")
        self.build(ok=False)
        self.assertFalse(self.out.exists())

    def test_utf8_notes_and_filenames(self):
        self.header.append("notes")
        for row in self.rows:
            row.append("检查字体")
        name = "images/正面.png"
        (self.batch / self.rows[0][5]).rename(self.batch / name)
        self.rows[0][5] = name
        self.build()
        self.command("check", self.out)
        with zipfile.ZipFile(self.out) as z:
            self.assertIn(name, z.namelist())
            self.assertIn("检查字体", z.read(INDEX).decode("utf-8-sig"))

    def test_no_overwrite(self):
        self.out.write_bytes(b"keep")
        self.build(ok=False)
        self.assertEqual(self.out.read_bytes(), b"keep")

    def test_invalid_rows(self):
        for column, value in [(0, "B"), (1, "001"), (2, "?"), (3, ""), (5, "../outside.png"),
                              (5, "images/front.png"), (5, "images/missing.png")]:
            with self.subTest(column=column, value=value):
                old = self.rows[1][column]
                self.rows[1][column] = value
                self.build(ok=False)
                self.assertFalse(self.out.exists())
                self.rows[1][column] = old

    def test_duplicate_content(self):
        (self.batch / self.rows[1][5]).write_bytes((self.batch / self.rows[0][5]).read_bytes())
        self.build(ok=False)
        self.assertFalse(self.out.exists())

    def test_tamper_detection(self):
        self.build()
        changed = io.BytesIO()
        Image.new("RGB", (8, 10), "red").save(changed, "PNG")
        other = self.work / "changed.zip"
        with zipfile.ZipFile(self.out) as src, zipfile.ZipFile(other, "w") as dst:
            for path in src.namelist():
                data = changed.getvalue() if path == self.rows[0][5] else src.read(path)
                dst.writestr(path, data)
        self.command("check", other, ok=False)


if __name__ == "__main__":
    unittest.main()
