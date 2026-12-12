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

from PIL import Image

INDEX = "00_资产索引.csv"
SUMMARY = "00_制作总结.md"
BASE = ["角色", "编号", "状态", "对照依据", "用途与复核重点", "包内路径"]
META = ["宽度 px", "高度 px", "SHA-256"]
FORMATS = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG", ".webp": "WEBP"}
STATES = "已确认 暂用 场景试用 待审 推荐待审 备选 退修 测试留档".split()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def safe_path(name):
    p = PurePosixPath(name)
    require(name and str(p) == name and not p.is_absolute() and ".." not in p.parts
            and not any(c in name for c in "\\:\x00\r\n"), f"路径无效 {name!r}")
    return p


def read_index(data, required):
    stream = io.StringIO(data.decode("utf-8-sig"), newline="")
    reader = csv.DictReader(stream, strict=True)
    fields = reader.fieldnames or []
    require(set(required) <= set(fields) and len(set(fields)) == len(fields),
            "列名缺失或重复，需要 " + "、".join(required))
    rows = list(reader)
    require(rows, "索引为空")
    seen = {k: set() for k in ("编号", "包内路径")}
    for i, r in enumerate(rows, 2):
        require(None not in r and all(v is not None for v in r.values()), f"第 {i} 行列数不符")
        require(all(r[k].strip() for k in required), f"第 {i} 行必填项为空")
        require(r["状态"] in STATES, f"第 {i} 行状态未知")
        require(r["角色"] == rows[0]["角色"], "请按角色分包")
        for k in seen:
            key = r[k].strip().casefold()
            require(key not in seen[k], f"第 {i} 行{k}重复")
            seen[k].add(key)
        require(safe_path(r["包内路径"]).suffix.lower() in FORMATS, f"第 {i} 行图片类型不支持")
    return fields, rows


def inspect(rows, read, verify):
    hashes = {}
    for r in rows:
        name = r["包内路径"]
        data = read(name)
        digest = hashlib.sha256(data).hexdigest()
        require(digest not in hashes, f"原图重复 {name} / {hashes.get(digest)}")
        hashes[digest] = name
        with Image.open(io.BytesIO(data)) as im:
            require(im.format == FORMATS[PurePosixPath(name).suffix.lower()], f"扩展名错误 {name}")
            require(getattr(im, "n_frames", 1) == 1, f"需要静态单图 {name}")
            im.load()
            values = [str(im.width), str(im.height), digest]
        for k, v in zip(META, values):
            if verify or r.get(k):
                require(r[k] == v, f"{name} 的 {k} 与索引不符")
            r[k] = v


def check(path):
    with zipfile.ZipFile(path) as z:
        names = [f.filename for f in z.infolist() if not f.is_dir()]
        require(len(names) == len(set(n.casefold() for n in names)), "包内文件名重复")
        for info in z.infolist():
            safe_path(info.filename.rstrip("/"))
            require(not stat.S_ISLNK(info.external_attr >> 16), "不接受符号链接")
        ids = [n for n in names if PurePosixPath(n).name == INDEX]
        require(len(ids) == 1, f"需要唯一的 {INDEX}")
        parent = PurePosixPath(ids[0]).parent
        _, rows = read_index(z.read(ids[0]), BASE + META)
        images = {n for n in names if PurePosixPath(n).suffix.lower() in FORMATS}
        require(images == {str(parent / r["包内路径"]) for r in rows}, "原图缺失或存在未登记图片")
        require(str(parent / SUMMARY) in names and z.read(str(parent / SUMMARY)).decode("utf-8-sig").strip(),
                f"缺少有效的 {SUMMARY}")
        require(z.testzip() is None, "ZIP 校验失败")
        inspect(rows, lambda name: z.read(str(parent / name)), True)
    counts = Counter(r["状态"] for r in rows)
    print(f"文件复核通过，共 {len(rows)} 张。", "、".join(f"{k} {v}" for k, v in counts.items()))
    print("已核对索引、图片解码、尺寸和 SHA-256。视觉质量和审定状态须另行核对。")
    print("内部归档保留原图和元数据。此检查不做匿名化，展示前须单独核对内容与许可。")


def build(index, summary, output):
    fields, rows = read_index(index.read_bytes(), BASE)
    require(output.suffix.lower() == ".zip", "输出名须以 .zip 结尾")
    root = index.resolve().parent
    text = summary.read_bytes()
    require(text.decode("utf-8-sig").strip(), "制作总结为空")
    # Keep only explicitly listed images. Never recurse through a reference folder.
    with output.open("xb") as fp:
        try:
            with zipfile.ZipFile(fp, "w") as z:
                def add(name):
                    source = root / name
                    require(source.resolve(strict=True).is_relative_to(root), "原图越出索引所在目录")
                    data = source.read_bytes()
                    z.writestr(name, data)
                    return data

                inspect(rows, add, False)
                buf = io.StringIO(newline="")
                writer = csv.DictWriter(buf, fields + [k for k in META if k not in fields])
                writer.writeheader()
                writer.writerows(rows)
                z.writestr(INDEX, buf.getvalue().encode("utf-8-sig"))
                z.writestr(SUMMARY, text)
            fp.flush()
            check(output)
        except BaseException:
            fp.close()
            output.unlink(missing_ok=True)
            raise


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="mode", required=True)
    sub.add_parser("check").add_argument("archive", type=Path)
    create = sub.add_parser("build")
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
        sys.exit(f"未通过：{exc}")
