"""Exercise the private gallery builder against synthetic images only."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.output = self.folder / 'review.zip'
        self.file = self.folder / 'index.csv'
        self.summary = self.folder / 'summary.md'
        self.summary.write_text('Internal review', encoding='utf-8')
        (self.folder / 'note.md').write_text('Notes', encoding='utf-8')
        (self.folder / 'unused.md').write_text('Private', encoding='utf-8')
        Image.new('RGB', (6, 8), 'blue').save(self.folder / 'one #.png')
        Image.new('RGB', (2, 3), 'blue').save(self.folder / 'two.png')
        self.header = (ROOT / 'templates' / 'series.csv').read_text().strip().split(',')
        self.rows = [dict(character='A', id='A01', status='recommended', reference='brief',
                          review_focus='</script>', path='one #.png'),
                     dict(character='A', id='D01', status='test_only', reference='A01',
                          review_focus='Collar', path='two.png', source_rectangle_xywh='1 2 2 3')]

    def run_cli(self, *args, error=None):
        with self.file.open('w', newline='', encoding='utf-8') as stream:
            writer = csv.DictWriter(stream, fieldnames=self.header)
            writer.writeheader()
            writer.writerows(self.rows)
        p = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'review_pack.py'),
                            self.file, self.summary, self.output, *args], capture_output=True, text=True)
        if error:
            self.assertNotEqual(p.returncode, 0)
            self.assertIn(error, p.stderr)
        else:
            self.assertEqual(p.returncode, 0, p.stderr)

    def test_private_gallery(self):
        self.run_cli('--note', 'note.md')
        with zipfile.ZipFile(self.output) as z:
            page = z.read('00_Gallery.html').decode()
            self.assertIn('note.md', z.namelist())
            self.assertNotIn('unused.md', z.namelist())
            self.assertEqual(page.count('</script>'), 1)
            data = json.loads(page.split('const rows=')[1].split(';\n')[0])
            self.assertEqual(data[0]['src'], 'one%20%23.png')
            self.assertEqual(data[1]['group'], 'Archive')
            self.assertEqual(data[0]['review'], '</script>')
        saved = self.output.read_bytes()
        self.run_cli(error='File exists')
        self.assertEqual(saved, self.output.read_bytes())

    def test_bad_crop(self):
        self.rows[1]['source_rectangle_xywh'] = '5 0 2 3'
        self.run_cli(error='Invalid crop bounds')
        self.rows[1]['source_rectangle_xywh'] = '0 0 2 3'
        Image.new('RGB', (2, 3), 'red').save(self.folder / 'two.png')
        self.run_cli(error='Crop pixels differ')
        self.assertFalse(self.output.exists())

    def test_ancestry(self):
        self.rows[0]['revision_of'] = 'Z99'
        self.run_cli(error='Unknown revision parent')
        self.rows[0]['revision_of'] = 'D01'
        self.run_cli(error='Circular crop')
        self.assertFalse(self.output.exists())

    def test_notes(self):
        self.run_cli('--note', '../note.md', error='Invalid path')
        self.run_cli('--note', 'two.png', error='Only relative Markdown')
        self.assertFalse(self.output.exists())

    def test_basic_chinese(self):
        self.header = (ROOT / 'templates' / 'index.zh-CN.csv').read_text(
            encoding='utf-8-sig').strip().split(',')
        self.rows = [dict(zip(self.header, ['A', 'A01', '已确认', '原图', '正面', 'one #.png']))]
        self.run_cli()
        with zipfile.ZipFile(self.output) as z:
            self.assertIn('00_资产索引.csv', z.namelist())
            self.assertIn('00_Gallery.html', z.namelist())
