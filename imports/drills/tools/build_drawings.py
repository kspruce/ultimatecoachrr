"""Draws the drill diagrams written in imports/drills/drawings/specs.js with
the site's own drawing code (static/js/drill_diagram.js and drill_spec.js) in
headless Chromium. Each drawing goes to imports/drills/drawings/<key>.json,
and the drill with that external_id in herd-drills.json (or grut-drills.json)
gets "drawing": "drawings/<key>.json", which `flask import-season` turns into
the drill's editor diagrams. Run from the repo root:

    python imports/drills/tools/build_drawings.py path/to/fabric.min.js [key ...]

fabric.min.js is fabric 5.3.0 (what the editor loads from the CDN), e.g. from
`npm pack fabric@5.3.0`. With keys, only those drawings are rebuilt.
--previews DIR also writes each stage as DIR/<key>-<n>.png, for checking.
"""
import base64
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
STATIC_JS = os.path.join(ROOT, 'app', 'static', 'js')
DRILLS = os.path.join(ROOT, 'imports', 'drills')
DRAWINGS = os.path.join(DRILLS, 'drawings')
SPECS = os.path.join(DRAWINGS, 'specs.js')
LIBRARIES = [os.path.join(DRILLS, 'herd-drills.json'), os.path.join(DRILLS, 'grut-drills.json')]


def render(fabric_path, keys=None):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        kwargs = {}
        if os.path.exists('/opt/pw-browsers/chromium'):
            kwargs['executable_path'] = '/opt/pw-browsers/chromium'
        browser = p.chromium.launch(**kwargs)
        page = browser.new_page()
        page.set_content('<!doctype html><html><body></body></html>')
        for path in (fabric_path, os.path.join(STATIC_JS, 'drill_diagram.js'),
                     os.path.join(STATIC_JS, 'drill_spec.js'), SPECS):
            page.add_script_tag(path=path)
        drawings = page.evaluate("""async keys => {
            const out = {};
            for (const spec of window.DRAWINGS) {
                if (keys && !keys.includes(spec.key)) continue;
                out[spec.key] = await window.buildDrawing(spec);
            }
            return out;
        }""", keys)
        browser.close()
    return drawings


def stable_ids(svg):
    """fabric numbers SVG filter ids across the whole run, so adding a drawing
    would change every later one; number them within each drawing instead."""
    ids = {}
    return re.sub(r'SVGID_\d+', lambda m: ids.setdefault(m.group(0), f'SVGID_{len(ids) + 1}'), svg)


def main(argv):
    previews = None
    if '--previews' in argv:
        i = argv.index('--previews')
        previews = argv[i + 1]
        del argv[i:i + 2]
    fabric_path, keys = argv[0], argv[1:] or None
    drawings = render(fabric_path, keys)
    if keys and set(keys) - set(drawings):
        sys.exit(f'No spec for {", ".join(sorted(set(keys) - set(drawings)))}')

    libraries = {}
    for path in LIBRARIES:
        with open(path, encoding='utf-8') as f:
            libraries[path] = json.load(f)
    by_id = {d['external_id']: (path, d) for path, data in libraries.items() for d in data['drills']}
    changed = set()
    for key, drawing in drawings.items():
        for image in drawing['images']:
            image['svg'] = stable_ids(image['svg'])
        if key not in by_id:
            sys.exit(f'{key}: no drill with that external_id')
        out = os.path.join(DRAWINGS, f'{key}.json')
        with open(out, 'w', encoding='utf-8') as f:
            json.dump(drawing, f, separators=(',', ':'))
            f.write('\n')
        path, drill = by_id[key]
        rel = f'drawings/{key}.json'
        if drill.get('drawing') != rel:
            drill['drawing'] = rel
            changed.add(path)
        if previews:
            os.makedirs(previews, exist_ok=True)
            for n, image in enumerate(drawing['images'], start=1):
                with open(os.path.join(previews, f'{key}-{n}.png'), 'wb') as f:
                    f.write(base64.b64decode(image['png']))
        stages = len(drawing['editor']['stages'])
        print(f'{key}: {stages} stage{"s" if stages != 1 else ""}, {os.path.getsize(out) // 1024} KB')
    for path in changed:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(libraries[path], f, indent=1, ensure_ascii=False)
            f.write('\n')
    print(f'{len(drawings)} drawings written; {len(changed)} drill file(s) updated')


if __name__ == '__main__':
    main(sys.argv[1:])
