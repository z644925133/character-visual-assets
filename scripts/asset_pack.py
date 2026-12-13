"""Build or verify an internal still-image ZIP. Originals and metadata are retained. Requires Python 3.9+ and Pillow."""
import argparse
import csv
import hashlib
import io
import stat
import sys
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath
from typing import NamedTuple

from PIL import Image

FORMATS = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG", ".webp": "WEBP"}


class Schema(NamedTuple):
    index: str
    summary: str
    base: tuple
    meta: tuple
    states: tuple


EN = Schema(
    "00_asset_index.csv", "00_production_summary.md",
    ("character", "id", "status", "reference", "review_focus", "path"),
    ("width_px", "height_px", "sha256"),
    ("approved", "provisional", "scene_trial", "pending", "recommended", "alternate", "revise", "test_only"),
)
ZH = Schema(
    "00_资产索引.csv", "00_制作总结.md",
    ("角色", "编号", "状态", "对照依据", "用途与复核重点", "包内路径"),
    ("宽度 px", "高度 px", "SHA-256"),
    ("已确认", "暂用", "场景试用", "待审", "推荐待审", "备选", "退修", "测试留档"),
)
SCHEMAS = (EN, ZH)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def safe_path(name):
    p = PurePosixPath(name)
    require(name and str(p) == name and not p.is_absolute() and ".." not in p.parts
            and not any(c in name for c in "\\:\x00\r\n"), f"Invalid path {name!r}")
    return p


def read_index(data, expected=None):
    stream = io.StringIO(data.decode("utf-8-sig"), newline="")
    reader = csv.DictReader(stream, strict=True)
    fields = reader.fieldnames or []
    require(len(set(fields)) == len(fields), "Duplicate column names")
    matches = [s for s in SCHEMAS if set(s.base) <= set(fields)]
    require(len(matches) == 1, "Use one complete English or Chinese index header")
    schema = matches[0]
    if expected is not None:
        require(schema == expected, "Index filename and header language disagree")
    reserved = {k for s in SCHEMAS if s != schema for k in s.base + s.meta}
    require(reserved.isdisjoint(fields), "Do not mix reserved English and Chinese columns")
    required = schema.base + (schema.meta if expected else ())
    require(set(required) <= set(fields), "Missing archive metadata columns")
    rows = list(reader)
    require(rows, "The index is empty")
    character, image_id, status, _, _, path = schema.base
    seen = {image_id: set(), path: set()}
    for i, row in enumerate(rows, 2):
        require(None not in row and all(v is not None for v in row.values()), f"Row {i} has the wrong field count")
        require(all(row[k].strip() for k in required), f"Row {i} has an empty required field")
        require(row[status] in schema.states, f"Row {i} has an unknown status")
        require(row[character] == rows[0][character], "Use one character per archive")
        for k in seen:
            key = row[k].strip().casefold()
            require(key not in seen[k], f"Duplicate {k} in row {i}")
            seen[k].add(key)
        require(safe_path(row[path]).suffix.lower() in FORMATS, f"Unsupported image format in row {i}")
    return schema, fields, rows


def inspect(schema, rows, read, verify):
    hashes = {}
    for row in rows:
        name = row[schema.base[-1]]
        data = read(name)
        digest = hashlib.sha256(data).hexdigest()
        require(digest not in hashes, f"Duplicate image {name} / {hashes.get(digest)}")
        hashes[digest] = name
        with Image.open(io.BytesIO(data)) as im:
            require(im.format == FORMATS[PurePosixPath(name).suffix.lower()], f"Wrong extension for {name}")
            require(getattr(im, "n_frames", 1) == 1, f"Expected a single still image in {name}")
            im.load()
            values = [str(im.width), str(im.height), digest]
        for key, value in zip(schema.meta, values):
            if verify or row.get(key):
                require(row[key] == value, f"{key} does not match the index for {name}")
            row[key] = value


def check(path):
    with zipfile.ZipFile(path) as archive:
        names = [f.filename for f in archive.infolist() if not f.is_dir()]
        require(len(names) == len(set(n.casefold() for n in names)), "Duplicate filenames in ZIP")
        for info in archive.infolist():
            safe_path(info.filename.rstrip("/"))
            require(not stat.S_ISLNK(info.external_attr >> 16), "Symbolic links are unsupported")
        indexes = [(s, PurePosixPath(n)) for n in names for s in SCHEMAS if PurePosixPath(n).name == s.index]
        require(len(indexes) == 1, "Expected exactly one recognized asset index")
        schema, index = indexes[0]
        parent = index.parent
        _, _, rows = read_index(archive.read(str(index)), expected=schema)
        images = {n for n in names if PurePosixPath(n).suffix.lower() in FORMATS}
        listed = {str(parent / r[schema.base[-1]]) for r in rows}
        require(images == listed, "Missing or unlisted images in ZIP")
        summary = str(parent / schema.summary)
        require(summary in names and archive.read(summary).decode("utf-8-sig").strip(),
                f"Missing or empty {schema.summary}")
        require(archive.testzip() is None, "ZIP integrity check failed")
        inspect(schema, rows, lambda name: archive.read(str(parent / name)), True)
    counts = Counter(r[schema.base[2]] for r in rows)
    print(f"Verified {len(rows)} image(s).", ", ".join(f"{k} {v}" for k, v in counts.items()))
    print("Checked the index, image decoding, dimensions and SHA-256 hashes.")
    print("Originals and metadata are retained. Review visual quality, privacy and permissions separately.")


def build(index, summary, output):
    schema, fields, rows = read_index(index.read_bytes())
    require(output.suffix.lower() == ".zip", "Output filename must end in .zip")
    root = index.resolve().parent
    text = summary.read_bytes()
    require(text.decode("utf-8-sig").strip(), "The production summary is empty")
    # Keep only explicitly listed images. Never recurse through a reference folder.
    with output.open("xb") as fp:
        try:
            with zipfile.ZipFile(fp, "w") as z:
                def add(name):
                    source = root / name
                    require(source.resolve(strict=True).is_relative_to(root), "Image path leaves the index directory")
                    data = source.read_bytes()
                    z.writestr(name, data)
                    return data

                inspect(schema, rows, add, False)
                buf = io.StringIO(newline="")
                writer = csv.DictWriter(buf, fields + [k for k in schema.meta if k not in fields])
                writer.writeheader()
                writer.writerows(rows)
                z.writestr(schema.index, buf.getvalue().encode("utf-8-sig"))
                z.writestr(schema.summary, text)
            fp.flush()
            check(output)
        except BaseException:
            fp.close()
            output.unlink(missing_ok=True)
            raise


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="mode", required=True)
    sub.add_parser("check", help="Verify an English or Chinese bundle without extracting it").add_argument("archive", type=Path)
    create = sub.add_parser("build", help="Create a new ZIP from an index and summary")
    for arg in ("index", "summary", "output"):
        create.add_argument(arg, type=Path)
    args = cli.parse_args()
    if args.mode == "build":
        build(args.index, args.summary, args.output)
    else:
        check(args.archive)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error, zipfile.BadZipFile, RuntimeError,
            Image.DecompressionBombError, SyntaxError, EOFError) as exc:
        sys.exit(f"Check failed. {exc}")
