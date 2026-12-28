#!/usr/bin/env python3
"""Take a base out of a save and keep it in a side file, then put it back.
Always writes NEW files; the input save is never changed.

  remove:   python PlanetCrafter_Remove_Base.py remove In.json Test.json --planet Magnetaris
  restore:  python PlanetCrafter_Remove_Base.py restore Test.json Back.json --parts Test.parts.json
  world:    python PlanetCrafter_Remove_Base.py world Source.json New.json --into Target.json
            copies world records (veins, elevators, loose junk: no position, not stored) from
            Source into a copy of Target. Same world only. Add --update to also take Source's
            values for records both saves have.
Options for remove:
  --box=x1,x2,y1,y2,z1,z2   only pieces inside this box
  --part 1/2                only the first half (2/2 the second, 1/4 a quarter, and so on)
"""
import argparse, json, sys
from pathlib import Path

PLANETS = {'prime':-1140328421,'humble':-486276833,'skeo':-440810600,'selenea':-1016990411,
           'toxicity':110910045,'magnetaris':1775452509,'aqualis':-1291310150}
KEEP_INV = {3, 4, 5, 6, 7}   # backpack, equipment, stash1, stash2, stash3

def load(path):
    sec = Path(path).read_bytes().decode('utf-8').split('@')
    if len(sec) < 9: sys.exit(f'{path}: not a save file')
    return sec

def split(section):
    """(start, raw records, end) so an unchanged section is rebuilt byte for byte."""
    start = section[:len(section) - len(section.lstrip())]
    end = section[len(section.rstrip()):]
    body = section.strip()
    return start, body.split('|') if body else [], end

def join(start, recs, end):
    return start + '|'.join(r if i == 0 or r.startswith(('\r', '\n')) else '\r' + r
                            for i, r in enumerate(x.lstrip('\r\n') if j == 0 else x
                                                  for j, x in enumerate(recs))) + end

def links(o):
    ids = [o.get('liId')] + str(o.get('siIds', '')).split(',')
    return [int(i) for i in ids if i]

def items_of(inv):
    return [int(i) for i in inv.get('woIds', '').split(',') if i]

def remove(a):
    sec = load(a.save)
    s3, objs, e3 = split(sec[3]); s4, invs, e4 = split(sec[4])
    obj = {d['id']: d for d in map(json.loads, objs)}
    inv = {d['id']: d for d in map(json.loads, invs)}
    planet = PLANETS.get(a.planet.lower()) or int(a.planet)
    box = [float(v) for v in a.box.split(',')] if a.box else None
    picked = []
    for o in obj.values():
        if not o.get('pos') or o.get('planet') != planet: continue
        p = [float(v) for v in o['pos'].split(',')]
        if box and not all(box[2*i] <= p[i] <= box[2*i+1] for i in range(3)): continue
        picked.append((p[0], p[2], o['id']))
    picked.sort()
    if a.part:
        n, total = map(int, a.part.split('/'))
        picked = picked[len(picked)*(n-1)//total : len(picked)*n//total]
    gone, gone_inv = {p[2] for p in picked}, set()
    todo = list(gone)
    while todo:                       # storages, and whatever sits inside them
        for k in links(obj[todo.pop()]):
            if k in KEEP_INV or k in gone_inv or k not in inv: continue
            gone_inv.add(k)
            for i in items_of(inv[k]):
                if i in obj and not obj[i].get('pos') and i not in gone:
                    gone.add(i); todo.append(i)
    # keep anything a remaining piece or storage still uses
    while True:
        shared_inv = {k for i, o in obj.items() if i not in gone for k in links(o)} & gone_inv
        shared_obj = {i for k, v in inv.items() if k not in gone_inv for i in items_of(v)
                      if i in gone and not obj[i].get('pos')}
        if not shared_inv and not shared_obj: break
        gone_inv -= shared_inv; gone -= shared_obj
    parts = {'objects': [r.strip() for r in objs if json.loads(r)['id'] in gone],
             'inventories': [r.strip() for r in invs if json.loads(r)['id'] in gone_inv]}
    sec[3] = join(s3, [r for r in objs if json.loads(r)['id'] not in gone], e3)
    sec[4] = join(s4, [r for r in invs if json.loads(r)['id'] not in gone_inv], e4)
    side = Path(a.out).with_suffix('.parts.json')
    if side.exists(): sys.exit(f'{side} already exists. Pick another output name.')
    side.write_text(json.dumps(parts), encoding='utf-8')
    Path(a.out).write_bytes('@'.join(sec).encode('utf-8'))
    print(f'Removed {len(picked)} pieces, {len(gone)-len(picked)} stored items, {len(gone_inv)} storages.')
    print(f'Kept in {side}')

def restore(a):
    if not a.parts: sys.exit('restore needs --parts')
    sec = load(a.save); parts = json.loads(Path(a.parts).read_text(encoding='utf-8'))
    s3, objs, e3 = split(sec[3]); s4, invs, e4 = split(sec[4])
    used = {json.loads(r)['id'] for r in objs}
    used_inv = {json.loads(r)['id'] for r in invs}
    back = [json.loads(r) for r in parts['objects']]
    back_inv = [json.loads(r) for r in parts['inventories']]
    clash = used & {o['id'] for o in back}
    if clash: sys.exit(f'{len(clash)} of these pieces are already in the save. Nothing written.')
    top = max(used_inv | {v['id'] for v in back_inv} | {100})
    new = {}
    for v in back_inv:                 # renumber a storage if the game reused its id
        if v['id'] in used_inv:
            top += 1; new[v['id']] = top; v['id'] = top
    for o in back:
        if o.get('liId') in new: o['liId'] = new[o['liId']]
        if o.get('siIds'): o['siIds'] = ','.join(str(new.get(int(i), int(i))) for i in str(o['siIds']).split(',') if i)
    dump = lambda d: json.dumps(d, separators=(',', ':'), ensure_ascii=False)
    raw = lambda old, d: old if json.loads(old) == d else dump(d)
    sec[3] = join(s3, objs + [raw(r, d) for r, d in zip(parts['objects'], back)], e3)
    sec[4] = join(s4, invs + [raw(r, d) for r, d in zip(parts['inventories'], back_inv)], e4)
    Path(a.out).write_bytes('@'.join(sec).encode('utf-8'))
    print(f'Put back {len(back)} records and {len(back_inv)} storages ({len(new)} renumbered).')

def world(a):
    if not a.into: sys.exit('world needs --into')
    src, dst = load(a.save), load(a.into)
    seed = lambda s: json.loads(s[8].strip().strip('|')).get('worldSeed')
    if seed(src) != seed(dst): sys.exit('These two saves are different worlds. Nothing written.')
    _, objs, _ = split(src[3]); _, invs, _ = split(src[4])
    held = {i for r in invs for i in items_of(json.loads(r))}
    found = {}
    for r in objs:
        o = json.loads(r)
        if 100000000 <= o['id'] < 200000000 and not o.get('pos') and o['id'] not in held:
            found[o['id']] = r.strip()
    start, recs, end = split(dst[3])
    have, updated, out = set(), 0, []
    for r in recs:
        o = json.loads(r); have.add(o['id']); r = r.strip()
        if a.update and o['id'] in found and not o.get('pos') and json.loads(found[o['id']]) != o:
            if json.loads(found[o['id']])['gId'] == o['gId']:
                r = found[o['id']]; updated += 1
        out.append(r)
    add = [r for i, r in found.items() if i not in have]
    dst[3] = join(start, out + add, end)
    Path(a.out).write_bytes('@'.join(dst).encode('utf-8'))
    print(f'Added {len(add)} world records, updated {updated}.')

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('action', choices=['remove', 'restore', 'world'])
p.add_argument('save'); p.add_argument('out')
p.add_argument('--planet'); p.add_argument('--box'); p.add_argument('--part'); p.add_argument('--parts'); p.add_argument('--into'); p.add_argument('--update', action='store_true')
a = p.parse_args()
if Path(a.out).exists(): sys.exit('Output must be a new file.')
if a.action == 'remove' and not a.planet: sys.exit('remove needs --planet')
{'remove': remove, 'restore': restore, 'world': world}[a.action](a)
