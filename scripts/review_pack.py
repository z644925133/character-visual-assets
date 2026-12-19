"""Build a private offline gallery with the standard archive and explicit Markdown notes."""
import argparse
import html
import io
import json
from pathlib import Path, PurePosixPath
import sys
import tempfile
from urllib.parse import quote
import zipfile

from PIL import Image

import asset_pack as pack


def check_frames(schema, rows, read):
    """Check native pixels and local parent IDs. External reference text stays free-form."""
    _, key, _, ref, _, path = schema.base
    items = {r[key]: r for r in rows}
    graph = {}
    count = 0
    for name, r in items.items():
        parents = set()
        revision = r.get('revision_of', '').strip()
        if revision:
            parents.add(revision)
        rectangle = r.get('source_rectangle_xywh', '').strip()
        if rectangle:
            parent = r[ref]
            parents.add(parent)
            pack.require(parent in items, f'{name} needs one indexed crop parent')
            coords = rectangle.split()
            pack.require(len(coords) == 4 and all(c.isdecimal() for c in coords),
                         f'Invalid crop rectangle for {name}')
            x, y, w, h = map(int, coords)
            with Image.open(io.BytesIO(read(items[parent][path]))) as src, \
                    Image.open(io.BytesIO(read(r[path]))) as tile:
                pack.require(w > 0 and h > 0 and x+w <= src.width and y+h <= src.height
                             and (w, h) == tile.size, f'Invalid crop bounds for {name}')
                expected = src.crop((x, y, x+w, y+h)).convert('RGBA')
                pack.require(expected.tobytes() == tile.convert('RGBA').tobytes(),
                             f'Crop pixels differ for {name}')
            count += 1
        pack.require(parents <= items.keys(), f'Unknown revision parent for {name}')
        graph[name] = parents
    while graph:
        ready = {k for k, v in graph.items() if not v}
        pack.require(ready, 'Circular crop or revision ancestry')
        graph = {k: v-ready for k, v in graph.items() if k not in ready}
    return count


def gallery(schema, rows, notes):
    code, key, status, ref, focus, path = schema.base
    data = []
    for r in rows:
        group = r.get('group') or r[key][0]
        if r[status] in ('test_only', '测试留档'):
            group = 'Archive'
        data.append(dict(id=r[key], group=group, src=quote(r[path], safe='/'),
                         title=r.get('view') or r.get('role') or Path(r[path]).stem,
                         look=r.get('look') or r.get('variant', ''), status=r[status],
                         size=' × '.join(r[n] for n in schema.meta[:2]),
                         source=r[ref], review=r[focus], use=r.get('allowed_use', '')))
    links = ' · '.join(f'<a href="{quote(n, safe="/")}">{html.escape(n)}</a>'
                       for n in [schema.summary, schema.index] + notes)
    page = Path(__file__).with_name('gallery.html').read_text(encoding='utf-8')
    payload = json.dumps(data, ensure_ascii=True).replace('<', r'\u003c')
    return page.replace('@@DATA@@', payload).replace('@@NAV@@', links, 1).replace(
        '@@TITLE@@', html.escape(rows[0][code]), 1)


def build(index, summary, output, notes):
    pack.require(output.suffix.lower() == '.zip', 'Output must end in .zip')
    root = index.resolve().parent
    extra = {}
    for name in notes:
        p = pack.safe_path(name)
        pack.require(p.suffix.lower() == '.md' and (root / p).resolve().is_relative_to(root),
                     'Only relative Markdown notes inside the batch are supported')
        pack.require(name not in extra, 'Duplicate note')
        data = (root / p).read_bytes()
        pack.require(data.decode('utf-8-sig').strip(), f'Empty note {name}')
        extra[name] = data
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / 'base.zip'
        pack.build(index, summary, base)
        with zipfile.ZipFile(base) as src:
            schema = next(s for s in pack.SCHEMAS if s.index in src.namelist())
            _, _, rows = pack.read_index(src.read(schema.index), schema)
            count = check_frames(schema, rows, src.read)
            page = gallery(schema, rows, list(extra))
            with output.open('xb') as fp:
                try:
                    with zipfile.ZipFile(fp, 'w', zipfile.ZIP_DEFLATED, compresslevel=3) as dest:
                        for name in src.namelist():
                            dest.writestr(name, src.read(name))
                        for name, data in extra.items():
                            dest.writestr(name, data)
                        dest.writestr('00_Gallery.html', page)
                    fp.flush()
                    pack.check(output)
                except BaseException:
                    fp.close()
                    output.unlink(missing_ok=True)
                    raise
    print(f'Gallery ready. Verified {count} native crops. Included {len(extra)} notes.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ('index', 'summary', 'output'):
        cli.add_argument(arg, type=Path)
    cli.add_argument('--note', action='append', default=[], help='Markdown path relative to index')
    args = cli.parse_args()
    try:
        build(args.index, args.summary, args.output, args.note)
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError) as err:
        sys.exit(f'Build failed. {err}')
