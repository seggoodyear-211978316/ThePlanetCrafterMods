#!/usr/bin/env python3
"""Copy placed pieces (and their chests) from one save into another.
Writes a NEW file; neither input is changed. Planet progress is never merged.

  python3 PlanetCrafter_Copy_Base.py source.json dest.json out.json --from Prime --to Humble
Options:
  --box x1,x2,y1,y2,z1,z2   only copy pieces inside this box (write it as --box=-1175,...)
  --types Foundation,pod    only copy these gId values
  --contents                copy the items inside chests too (default: chests arrive empty)
  --include-stash           also copy pieces linked to stash inventory 43
"""
import argparse, json, math, random, re
from pathlib import Path

PLANETS = {'prime':-1140328421,'humble':-486276833,'skeo':-440810600,'selenea':-1016990411,
           'toxicity':110910045,'magnetaris':1775452509,'aqualis':-1291310150}

def pid(v): return PLANETS.get(v.lower()) or int(v)

def load(path):
    text = Path(path).read_bytes().decode('utf-8')
    sec = text.split('@')
    if len(sec) < 9: raise SystemExit(f'{path}: not a save file')
    return text, sec

def records(section):
    out = []
    for line in section.splitlines():
        s = line.strip().rstrip('|')
        if s.startswith('{'): out.append(json.loads(s))
    return out

def dump(d): return json.dumps(d, separators=(',', ':'), ensure_ascii=False)

def append(section, new, nl):
    if not new: return section
    body = section.rstrip()
    tail = section[len(body):]
    if body and not body.endswith('|'): body += '|' + nl
    elif body: body += nl
    else: body = nl
    return body + ('|' + nl).join(dump(d) for d in new) + (tail or nl)

def pos(d): return tuple(map(float, d['pos'].split(',')))

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('source'); a.add_argument('dest'); a.add_argument('out')
    a.add_argument('--from', dest='src', required=True, type=pid)
    a.add_argument('--to', dest='dst', type=pid)
    a.add_argument('--box'); a.add_argument('--types')
    a.add_argument('--contents', action='store_true'); a.add_argument('--include-stash', action='store_true')
    o = a.parse_args(); target = o.dst or o.src
    if Path(o.out).resolve() in (Path(o.source).resolve(), Path(o.dest).resolve()):
        raise SystemExit('Output must be a new file.')
    _, s = load(o.source); text, d = load(o.dest)
    so, si = records(s[3]), {r['id']: r for r in records(s[4])}
    do, di = records(d[3]), records(d[4])
    items = {r['id']: r for r in so}
    used = {r['id'] for r in do}
    next_inv = max([r['id'] for r in di] + [100]) + 1
    here = [(r['gId'], pos(r)) for r in do if r.get('pos') and r.get('planet') == target]
    box = list(map(float, o.box.split(','))) if o.box else None
    types = set(o.types.split(',')) if o.types else None
    new_obj, new_inv, linked, skipped, stash, missing = [], [], {}, 0, 0, 0

    def fresh():
        while True:
            n = random.randint(200000000, 209999999)
            if n not in used: used.add(n); return n

    def copy_inv(old):
        nonlocal next_inv, missing
        if old in linked: return linked[old]          # shared chests stay shared
        if old not in si: missing += 1; return None
        new = linked[old] = next_inv; next_inv += 1
        ids = []
        if o.contents:
            for t in filter(None, si[old].get('woIds', '').split(',')):
                if int(t) in items:
                    ids.append(str(clone(items[int(t)])['id']))
        new_inv.append({**si[old], 'id': new, 'woIds': ','.join(ids)})
        return new

    def clone(r):
        c = {**r, 'id': fresh()}
        if 'planet' in c: c['planet'] = target
        new_obj.append(c)
        if c.get('liId'):
            n = copy_inv(c['liId'])
            if n: c['liId'] = n
            else: del c['liId']
        if c.get('siIds'):
            ns = [copy_inv(int(x)) for x in str(c['siIds']).split(',') if x]
            c['siIds'] = ','.join(str(n) for n in ns if n)
        return c

    for r in so:
        if not r.get('pos') or r.get('planet') != o.src or r['gId'] == 'EscapePod': continue
        p = pos(r)
        if box and not all(box[2*i] <= p[i] <= box[2*i+1] for i in range(3)): continue
        if types and r['gId'] not in types: continue
        if r.get('liId') == 43 and not o.include_stash: stash += 1; continue
        if any(g == r['gId'] and math.dist(p, q) < 0.1 for g, q in here): skipped += 1; continue
        clone(r)

    nl = (re.search(r'\|(\r\n|\r|\n)', text) or re.search(r'(\r\n|\r|\n)', text)).group(1)
    d[3] = append(d[3], new_obj, nl); d[4] = append(d[4], new_inv, nl)
    Path(o.out).write_bytes('@'.join(d).encode('utf-8'))
    placed = sum(1 for r in new_obj if r.get('pos'))
    print(f'Pieces copied: {placed}; items inside: {len(new_obj)-placed}; inventories: {len(new_inv)}')
    print(f'Already there: {skipped}; stash skipped: {stash}; links with no inventory record: {missing}')

if __name__ == '__main__': main()
