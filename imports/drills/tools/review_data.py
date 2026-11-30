"""Writes the data file for the drawing review checklist (a claude.ai page):
one JSON array, a record per line, of every drawing in specs.js order, with
its stages as SVG. Run from the repo root:

    python imports/drills/tools/review_data.py OUT.json
"""
import hashlib
import json
import os
import re
import sys

DRILLS = os.path.join('imports', 'drills')
SPECS = os.path.join(DRILLS, 'drawings', 'specs.js')


def main(out):
    drills = {d['external_id']: d for d in json.load(open(os.path.join(DRILLS, 'herd-drills.json')))['drills']}
    spec = open(SPECS, encoding='utf-8').read()
    batch, records = 1, []
    for line in spec.splitlines():
        m = re.match(r'\s*// ---- Batch (\d+)', line)
        if m:
            batch = int(m.group(1))
        k = re.search(r"key: '([\w-]+)'", line)
        if not k:
            continue
        key = k.group(1)
        drawing = json.load(open(os.path.join(DRILLS, 'drawings', f'{key}.json')))
        d = drills[key]
        editor = drawing['editor']
        rev = hashlib.sha1(json.dumps(editor, sort_keys=True).encode()).hexdigest()[:12]
        records.append({
            'id': key, 'title': d['title'], 'batch': batch, 'rev': rev,
            'focus': d.get('focus_area') or '', 'source': d.get('source') or '',
            'setup': d.get('setup_instructions') or '',
            'stages': [{'name': st['name'], 'notes': st['notes'], 'svg': img['svg']}
                       for st, img in zip(editor['stages'], drawing['images'])],
        })
    with open(out, 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in records) + '\n]\n')
    print(f'{len(records)} drawings, {os.path.getsize(out) // 1024} KB')


if __name__ == '__main__':
    main(sys.argv[1])
