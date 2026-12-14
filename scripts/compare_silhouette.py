"""Compare visible clothing outlines in two aligned stills. Read only, no network."""
import argparse
import json
import statistics
import sys

from PIL import Image, ImageOps


def sample(path, box, band, baseline, edge, cutoff, light):
    with Image.open(path) as src:
        if getattr(src, "n_frames", 1) != 1:
            raise ValueError("Use one still per input")
        src.load()
        image = ImageOps.exif_transpose(src)
        left, top, right, bottom = box or (0, 0, *image.size)
        if not (0 <= left < right <= image.width and 0 <= top < bottom <= image.height):
            raise ValueError("Box must lie inside the oriented image")
        crop = image.crop((left, top, right, bottom)).convert("RGBA")
    width, height = crop.size
    gray = crop.convert("L")
    alpha = crop.getchannel("A")

    def measure(pair):
        start, stop = pair
        if not 0 <= start < stop <= 1:
            raise ValueError("Band must satisfy 0 <= start < end <= 1")
        rows = range(int(start * height), int(stop * height))
        if len(rows) < 3:
            raise ValueError("Use at least three rows per band")
        values = []
        for y in rows:
            hits = []
            for x, level in enumerate(gray.crop((0, y, width, y + 1)).tobytes()):
                if alpha.getpixel((x, y)) >= 128 and (level > cutoff if light else level < cutoff):
                    hits.append(x)
            if not hits:
                raise ValueError(f"No foreground on row {top + y}. Check contrast and bands")
            a, b = hits[0], hits[-1]
            if (edge != "right" and a == 0) or (edge != "left" and b == width - 1):
                raise ValueError(f"Outline meets the box edge on row {top + y}")
            if any(j != i + 1 for i, j in zip(hits, hits[1:])):
                raise ValueError(f"Ambiguous outline on row {top + y}. Isolate one shape or inspect manually")
            values.append(b - a + 1 if edge == "width" else (a if edge == "left" else b))
        return statistics.median(values)

    value = measure(band)
    if baseline is not None:
        ref = measure(baseline)
        value = ref - value if edge == "left" else value - ref
    return {"pixels": value, "span_px": height, "ratio": value / height}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before")
    p.add_argument("after")
    p.add_argument("--box", nargs=4, type=int, metavar=("L", "T", "R", "B"),
                   help="Shared pixel box, right and bottom excluded. Default is the full frame")
    p.add_argument("--after-box", nargs=4, type=int, metavar=("L", "T", "R", "B"),
                   help="Override the box for the second image using the same physical landmarks")
    p.add_argument("--band", nargs=2, type=float, required=True, help="Start/end fractions of box height")
    p.add_argument("--edge", choices=("width", "left", "right"), default="width")
    p.add_argument("--baseline", nargs=2, type=float, help="Second band for a left or right offset")
    p.add_argument("--cutoff", type=int, default=150, help="Grayscale threshold from 1 to 254")
    p.add_argument("--light", action="store_true", help="For light subjects on a dark background")
    args = p.parse_args()
    if not 1 <= args.cutoff <= 254:
        p.error("Cutoff must be between 1 and 254")
    if (args.edge == "width") != (args.baseline is None):
        p.error("Use a baseline only with left or right, which require one")
    if args.baseline and max(args.band[0], args.baseline[0]) < min(args.band[1], args.baseline[1]):
        p.error("Use non-overlapping bands")
    params = (args.band, args.baseline, args.edge, args.cutoff, args.light)
    before = sample(args.before, args.box, *params)
    after = sample(args.after, args.after_box or args.box, *params)
    print(json.dumps({"edge": args.edge, "before": before, "after": after,
                      "delta_pp": round(100 * (after["ratio"] - before["ratio"]), 4)}))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        sys.exit(f"Unverified — {exc}")
