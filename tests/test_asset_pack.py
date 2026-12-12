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
INDEX = "00_资产索引.csv"
SUMMARY = "00_制作总结.md"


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
            ["A", "001", "已确认", "设计稿", "正面轮廓", "images/front.png"],
            ["A", "002", "待审", "001", "斜侧面与遮挡", "images/angle.png"],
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
            self.assertEqual(header, self.header + ["宽度 px", "高度 px", "SHA-256"])
            self.assertEqual([r[:6] for r in rows], self.rows)
            for n, row in enumerate(rows):
                original = (self.batch / row[5]).read_bytes()
                self.assertEqual(archive.read(row[5]), original)
                self.assertEqual(row[6:], [str(8 + n), "10", hashlib.sha256(original).hexdigest()])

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
