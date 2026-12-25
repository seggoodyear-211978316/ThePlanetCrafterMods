#!/usr/bin/env python3
"""
Helper for PlanetCrafter_Checks.py (keep both files in the same folder).
Finds and separates pieces. Your input files are never changed.

  find     python PlanetCrafter_Tools.py find 1182.5,-1018,1029.4 Save1.json Save2.json
  split    python PlanetCrafter_Tools.py split Save.json --out parts
  extract  python PlanetCrafter_Tools.py extract Source.json --dest MySave.json --out parts --planet Aqualis
"""
import argparse, collections, math, sys
from pathlib import Path
from PlanetCrafter_Checks import Save, Index, rotation, only_in_b, paste_lines, planet_id, pname


def write(folder, name, text, inputs):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    if path.resolve() in inputs:
        sys.exit(f'Refusing to overwrite an input file: {path}')
    path.write_bytes(text.encode('utf-8'))
    print('Wrote', path)


def find(args):
    """Which files have a piece at or near a spot, including above and below."""
    x, y, z = map(float, args.spot.split(','))
    for name in args.files:
        hits = [o for o in Save(name).placed
                if math.hypot(o['_pos'][0] - x, o['_pos'][2] - z) <= args.radius
                and abs(o['_pos'][1] - y) <= args.height]
        print(f'\n{name}: {len(hits)}')
        for o in sorted(hits, key=lambda o: o['_pos'][1]):
            print(f"  line {o['_line']}: {o['gId']} {o['pos']} on {pname(o.get('planet'))}")


def split(args):
    """One paste file of placed pieces per planet (objects only, IDs unchanged)."""
    save = Save(args.save)
    groups = collections.defaultdict(list)
    for o in save.placed:
        groups[o.get('planet')].append(o)
    for planet, items in groups.items():
        items.sort(key=lambda o: (o['gId'], o['_pos'][1]))
        print(f'{pname(planet)}: {len(items)}')
        write(Path(args.out), f'{pname(planet)}_objects.txt',
              paste_lines([o['_raw'] for o in items]), {save.path.resolve()})


def extract(args):
    """Chosen pieces, with chest contents, renumbered to fit into --dest."""
    source, dest = Save(args.save), Save(args.dest)
    box = [float(v) for v in args.box.split(',')] if args.box else None
    if box and len(box) != 6:
        sys.exit('--box needs six numbers: x1,x2,y1,y2,z1,z2')
    wanted_types = set(args.types.split(',')) if args.types else None
    target = args.to
    existing = Index(dest.placed, 0.1)
    pieces, skipped = [], 0
    for o in source.placed:
        if o['gId'] == 'EscapePod' or (args.planet is not None and o.get('planet') != args.planet):
            continue
        if wanted_types and o['gId'] not in wanted_types:
            continue
        if box and not all(box[2*i] <= o['_pos'][i] <= box[2*i+1] for i in range(3)):
            continue
        planet = o.get('planet') if target is None else target
        probe = dict(o, planet=planet)
        if any(rotation(m) == rotation(o) for m in existing.near(probe)):
            skipped += 1
            continue
        existing.add(probe)
        if target is not None:
            o = dict(o, _raw=o['_raw'].replace(f'"planet":{o.get("planet")}', f'"planet":{target}'))
        pieces.append(o)
    objects, inventories, lost = only_in_b(dest, source, pieces, args.keep_links)
    print(f'Pieces: {len(pieces)}; already in destination: {skipped}; '
          f'items inside: {len(objects) - len(pieces)}; storage records: {len(inventories)}')
    if lost:
        print('WARNING: storage records not found in source:', sorted(set(lost)))
    inputs = {source.path.resolve(), dest.path.resolve()}
    write(Path(args.out), 'extract_objects_PASTE.txt', paste_lines(objects), inputs)
    write(Path(args.out), 'extract_inventories_PASTE.txt', paste_lines(inventories), inputs)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='command', required=True)
    f = sub.add_parser('find')
    f.add_argument('spot', help='x,y,z'); f.add_argument('files', nargs='+')
    f.add_argument('--radius', type=float, default=1.5); f.add_argument('--height', type=float, default=18)
    f.set_defaults(run=find)
    s = sub.add_parser('split')
    s.add_argument('save'); s.add_argument('--out', required=True); s.set_defaults(run=split)
    e = sub.add_parser('extract')
    e.add_argument('save'); e.add_argument('--dest', required=True); e.add_argument('--out', required=True)
    e.add_argument('--planet', type=planet_id); e.add_argument('--to', type=planet_id, help='move to this planet')
    e.add_argument('--box'); e.add_argument('--types'); e.add_argument('--keep-links', action='store_true')
    e.set_defaults(run=extract)
    # allow negative coordinates such as -10,-15,6 without them looking like options
    argv = sys.argv[1:]
    if argv[:1] == ['find'] and len(argv) > 1 and argv[1].startswith('-') and ',' in argv[1]:
        argv[1] = ' ' + argv[1]
    args = p.parse_args(argv)
    args.run(args)


if __name__ == '__main__':
    main()
