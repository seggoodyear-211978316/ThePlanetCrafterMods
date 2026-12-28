#!/usr/bin/env python3
"""
PlanetCrafter_Checks_v2.py This is The Tinker Tom Railroad Version 2 For TinKerING!!
Planet Crafter save checker. Your input files are never changed.
Every run also writes REVIEW_IMMEDIATELY.txt (strict overlap pass).

  Check one save:     python PlanetCrafter_Checks.py MySave.json
  Compare two:        python PlanetCrafter_Checks.py A.json B.json
  Write paste files:  python PlanetCrafter_Checks.py A.json B.json --out results
  Prepare for merge:  python PlanetCrafter_Checks.py A.json B.json --out results --for-merge

A is the save you are working on. B is a template or another save.
BACK UP YOUR SAVES FIRST.
"""
import argparse, collections, json, math, re, sys
from pathlib import Path

PLANETS = {-1140328421: 'Prime', -486276833: 'Humble', -440810600: 'Skeo',
           -1016990411: 'Selenea', 110910045: 'Toxicity',
           1775452509: 'Magnetaris', -1291310150: 'Aqualis'}


def pname(p):
    return PLANETS.get(p, str(p))


def planet_id(text):
    for number, name in PLANETS.items():
        if name.lower() == text.lower():
            return number
    return int(text)


def record(line):
    text = line.strip().rstrip('|')
    if not text.startswith('{'):
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


class Save:
    def __init__(self, path):
        self.path = Path(path)
        self.text = self.path.read_bytes().decode('utf-8', errors='strict')
        self.sections = self.text.split('@')
        self.full = len(self.sections) >= 9
        self.objects, self.inventories, self.bad = [], {}, []
        for number, line in enumerate(self.text.splitlines(), 1):
            line = line.lstrip('\ufeff')
            item = record(line)
            if item is None:
                if line.strip().startswith('{"id"'):
                    self.bad.append(number)
                continue
            raw = line.strip().rstrip('|')
            if 'gId' in item:
                item['_line'], item['_raw'] = number, raw
                if item.get('pos'):
                    item['_pos'] = tuple(map(float, item['pos'].split(',')))
                self.objects.append(item)
            elif 'woIds' in item:
                item['_raw'] = raw
                self.inventories[item['id']] = item
        self.placed = [o for o in self.objects if '_pos' in o]
        self.by_id = {o['id']: o for o in self.objects}

    def planets(self):
        return {o.get('planet') for o in self.placed}


def rotation(item):
    try:
        q = [float(v) for v in item.get('rot', '0,0,0,1').split(',')]
    except ValueError:
        return item.get('rot')
    for c in q:
        if abs(c) > 1e-4:
            if c < 0:
                q = [-v for v in q]
            break
    return tuple(round(v, 3) for v in q)


class Index:
    """Fast 'is there a piece of this type near here?' lookup."""
    def __init__(self, objects, distance):
        self.distance, self.cell = distance, max(distance, 1.0)
        self.grid = collections.defaultdict(list)
        for o in objects:
            self.add(o)

    def key(self, o):
        return tuple(math.floor(v / self.cell) for v in o['_pos'])

    def add(self, o):
        self.grid[(o.get('planet'), o['gId'], self.key(o))].append(o)

    def near(self, o):
        x, y, z = self.key(o)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in (-1, 0, 1):
                    for b in self.grid.get((o.get('planet'), o['gId'], (x+i, y+j, z+k)), []):
                        if math.dist(o['_pos'], b['_pos']) <= self.distance:
                            yield b


def find_doubles(save, distance):
    """Returns (safe to remove, needs a human). Each entry is (extra, kept)."""
    seen, safe, check = Index([], distance), [], []
    for o in save.placed:
        twins = [b for b in seen.near(o) if rotation(b) == rotation(o)]
        if not twins:
            seen.add(o)
            continue
        kept = twins[0]
        same = all(o.get(k) == kept.get(k) for k in ('pnls', 'text', 'color'))
        linked = o.get('liId') or o.get('siIds')
        (safe if same and not linked else check).append((o, kept))
    return safe, check


# Structures with a fixed grid step: two of the same type closer than this overlap partway.
GRID_STEPS = {'Foundation': 6.0, 'pod': 8.0, 'Farm1': 6.0, 'Farm2': 6.0}
REVIEW_FILE = 'REVIEW_IMMEDIATELY.txt'


# Normal in game, so never flagged.
ALWAYS_FINE = ('ToxicGoo', 'RocketDrones', 'RocketInformations',
               'Rod-', 'Iron', 'Cobalt', 'Magnesium', 'Uraninite', 'Uranim',
               'astrofood', 'astrofood2', 'WaterBottle1', 'OxygenCapsule1',
               'Magnets2', 'AntiToxinsExplosive2', 'MagnetarQuartz', 'Titanium',
               'Iridium', 'Phosphorus', 'Silicon', 'Minable-', 'Obsidian',
               'Aluminium', 'Osmium', 'Alloy')  # dropped items on the ground


# Normal in game, so never flagged.
# stacked Container on the ground
# Add any other stackable container IDs here later (keep the trailing comma if there's only one)
STACKABLE_CONTAINERS = ('Container1', 'Container_Valriz_Golden', 'Container_Valriz_Tiny',)


def expected(a, b):
    """Overlaps that are part of the game, not a problem."""
    if a['gId'].startswith(ALWAYS_FINE) or b['gId'].startswith(ALWAYS_FINE):
        return True
    if a['gId'] == b['gId'] and a['gId'] in ('CookCocoaGrowable', 'Vegetable0Growable', 'Vegetable1Growable', 'Vegetable2Growable', 'Vegetable3Growable') and a['pos'] != b['pos']:  # flower bed, but not exact copies
        return True
    kinds = (a['gId'], b['gId'])
    if any(k in ('Farm1', 'Farm2') for k in kinds) and any(k.endswith('Growable') for k in kinds):  # crops grow in the farm
        return True
    orbit = (-500.0, -500.0, -500.0)
    if (a['_pos'] == b['_pos'] == orbit
            and (a['gId'].startswith('SpaceMultiplier') or b['gId'].startswith('SpaceMultiplier'))):
        return True
    if a['gId'].startswith(STACKABLE_CONTAINERS) and b['gId'].startswith(STACKABLE_CONTAINERS):
        ax, ay, az = a['_pos']
        bx, by, bz = b['_pos']
        if abs(ax - bx) < 0.5 and abs(az - bz) < 0.5 and abs(ay - by) > 0.1:
            return True
    return False


def strict_overlaps(save, distance):
    """Every overlapping pair, even ones the doubles check tolerates. Removes nothing."""
    pieces = [o for o in save.placed if o['_pos'] != (0.0, 0.0, 0.0)]
    cell = max([distance, 1.0] + list(GRID_STEPS.values()))
    grid = collections.defaultdict(list)
    found = []
    for o in pieces:
        planet = o.get('planet')
        x, y, z = (math.floor(v / cell) for v in o['_pos'])
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in (-1, 0, 1):
                    for b in grid.get((planet, x+i, y+j, z+k), []):
                        gap = math.dist(o['_pos'], b['_pos'])
                        flat = math.hypot(o['_pos'][0] - b['_pos'][0], o['_pos'][2] - b['_pos'][2])
                        if expected(o, b):
                            continue
                        step = GRID_STEPS.get(o['gId']) if o['gId'] == b['gId'] else None
                        if gap <= distance:
                            turn = 'same rotation' if rotation(o) == rotation(b) else 'different rotation'
                            found.append((0 if turn == 'same rotation' else 1, gap, turn, b, o))
                        elif step and abs(o['_pos'][1] - b['_pos'][1]) < 1 and flat < step - 0.1:
                            found.append((2, gap, 'partway overlap', b, o))
        grid[(planet, x, y, z)].append(o)
    return sorted(found, key=lambda f: (f[0], f[1]))
    
    
LOOSE = ('ToxicGoo', 'Rod-', 'Iron', 'Cobalt', 'Uraninite', 'Magnesium', 'astrofood', 'astrofood2', 'WaterBottle1', 'OxygenCapsule1', 'Magnets2', 'AntiToxinsExplosive2', 'MagnetarQuartz', 'Titanium', 'Iridium', 'Phosphorus', 'Silicon', 'Minable-', 'Obsidian', 'Aluminium', 'Uranim', 'Osmium', 'Alloy')


def tier(found):
    rank, _, _, b, o = found
    if b['_pos'] == o['_pos'] == (-500.0, -500.0, -500.0):
        return 4  # rockets and orbit items are stored on one shared spot
    if b['gId'].startswith(LOOSE + ('EscapePod',)) or o['gId'].startswith(LOOSE + ('EscapePod',)):
        return 3
    return rank


def review_text(labels_saves, distance):
    titles = ('REVIEW FIRST: same spot, same rotation', 'Same spot, different rotation (may be intended)',
              'Same type, overlapping partway', 'Escape pods (deconstruct spare ones with the multi-tool) and other low priority',
              'Orbit storage spot -500,-500,-500 (expected)')
    out = ['REVIEW IMMEDIATELY - nothing has been changed or removed', '']
    for label, save in labels_saves:
        found = strict_overlaps(save, distance)
        out.append(f'=== {label}: {save.path.name}: {len(found)} overlapping pairs ===')
        out.extend(f'   {sum(tier(f) == n for f in found):>3}  {t}' for n, t in enumerate(titles))
        for n, title in enumerate(titles):
            group = [f for f in found if tier(f) == n]
            out.append(f'-- {title}: {len(group)}')
            for _, gap, turn, b, o in group:
                out.append(f'  {pname(o.get("planet"))} | {gap:.2f} apart')
                out.append(f'    {describe(b)} (id {b["id"]})')
                out.append(f'    {describe(o)} (id {o["id"]})')
        out.append('')
    return '\n'.join(out) + '\n'


# Approximate widths in game units. Height is not stored, so only near-level pieces are compared.
FOOTPRINT = {'pod': 8, 'podAngle': 6, 'PodUnderground': 8, 'Pod4x': 16,
             'Pod9xA': 24, 'Pod9xB': 24, 'Pod9xC': 24,
             'Foundation': 6, 'FoundationAngle': 6, 'FoundationSlope': 6,
             'Farm1': 6, 'Farm2': 6}


def identity(o):
    return (o.get('planet'), o['gId'], o.get('pos'), o.get('rot'))


def reference_text(old, new, label):
    """What changed since a known-good save: new buildings that collide, and pieces that vanished."""
    before = collections.Counter(map(identity, old.placed))
    fresh, left = set(), before.copy()
    for o in new.placed:
        if left[identity(o)]:
            left[identity(o)] -= 1
        else:
            fresh.add(id(o))
    pieces = [o for o in new.placed if o['gId'] in FOOTPRINT]
    hits = []
    for i, a in enumerate(pieces):
        for b in pieces[i + 1:]:
            if not (id(a) in fresh or id(b) in fresh) or a.get('planet') != b.get('planet'):
                continue
            kinds = (a['gId'], b['gId'])
            if 'Farm1' in kinds and any(k.startswith('Foundation') for k in kinds):
                continue  # a farm is meant to sit on a foundation
            (ax, ay, az), (bx, by, bz) = a['_pos'], b['_pos']
            limit = (FOOTPRINT[a['gId']] + FOOTPRINT[b['gId']]) / 2 - 0.5
            if abs(ay - by) < 3 and abs(ax - bx) < limit and abs(az - bz) < limit:
                hits.append((a, b) if id(b) in fresh else (b, a))
    hits.sort(key=lambda h: (str(h[1].get('planet')), h[1]['_pos'][1], h[1]['_pos'][0], h[1]['_pos'][2]))
    out = [f'=== {label}: NEW BUILDING PIECES OVERLAPPING (compared with {old.path.name}): {len(hits)} ===',
           'Some may be intended. Check each spot in game.']
    for a, b in hits:
        tag = 'new' if id(a) in fresh else 'was already there'
        out.append(f'  {pname(b.get("planet"))} level {b["_pos"][1]:g}')
        out.append(f'    {describe(a)} (id {a["id"]}, {tag})')
        out.append(f'    {describe(b)} (id {b["id"]}, new)')
    after = collections.Counter(map(identity, new.placed))
    gone, spare = [], after.copy()
    for o in old.placed:
        if spare[identity(o)]:
            spare[identity(o)] -= 1
        else:
            gone.append(o)
    out += ['', f'=== PIECES IN {old.path.name} THAT ARE NOT IN {new.path.name}: {len(gone)} ===']
    for o in gone:
        out.append(f'  {describe(o)} (id {o["id"]})')
        inv = old.inventories.get(o.get('liId'))
        held = [i for i in (inv or {}).get('woIds', '').split(',') if i]
        if held:
            lost = sum(int(i) not in new.by_id for i in held)
            out.append(f'    held {len(held)} items; {lost} of them are no longer in the save')
    owners = {o['liId']: o for o in old.objects if o.get('liId')}
    shrunk = []
    for number, inv in old.inventories.items():
        lost = [int(i) for i in inv.get('woIds', '').split(',') if i and int(i) not in new.by_id]
        if lost:
            shrunk.append((len(lost), number, lost))
    out += ['', f'=== STORED ITEMS NO LONGER IN THE SAVE: {sum(n for n, _, _ in shrunk)} ===',
            'Items you used in game since the older save will show here too.']
    for count, number, lost in sorted(shrunk, reverse=True):
        o = owners.get(number)
        where = f'{o["gId"]} at {o.get("pos")} on {pname(o.get("planet"))}' if o else 'no container found'
        kinds = collections.Counter(old.by_id[i]['gId'] for i in lost if i in old.by_id)
        out.append(f'  storage {number} ({where}): {count}')
        out.append('    ' + ', '.join(f'{g} x{n}' for g, n in kinds.most_common()))
    return '\n'.join(out) + '\n'


def describe(o):
    return (f"line {o['_line']}: {o['gId']} at {o.get('pos')} on {pname(o.get('planet'))}")


def cleaned_text(save, remove):
    """The save text without the given line numbers, with '|' separators kept valid."""
    lines = [l for n, l in enumerate(save.text.splitlines(True), 1) if n not in remove]
    sections = ''.join(lines).split('@')
    body = sections[3].rstrip()
    tail = sections[3][len(body):]
    sections[3] = body.rstrip('|') + tail
    return '@'.join(sections)


def paste_lines(records):
    return '|\r\n'.join(records)


def only_in_b(a, b, pieces, keep_links):
    """Objects and inventory records from B, renumbered so they don't clash with A."""
    used = set(a.by_id)
    next_id = 200000000
    next_inv = max(list(a.inventories) + [100]) + 1
    objects, inventories, mapped, missing = [], [], {}, []

    def new_id(old):
        nonlocal next_id
        if old not in used:
            used.add(old)
            return old
        while next_id in used or next_id in b.by_id:
            next_id += 1
        used.add(next_id)
        return next_id

    def take_inventory(old):
        nonlocal next_inv
        if old in mapped:
            return mapped[old]
        if keep_links and old in a.inventories:
            mapped[old] = old
            return old
        if old not in b.inventories:
            missing.append(old)
            return old
        mapped[old], next_inv = next_inv, next_inv + 1
        source = b.inventories[old]
        contents = [take(b.by_id[int(i)]) for i in source.get('woIds', '').split(',')
                    if i and int(i) in b.by_id]
        data = {k: v for k, v in source.items() if k != '_raw'}
        data.update(id=mapped[old], woIds=','.join(map(str, contents)))
        inventories.append(json.dumps(data, separators=(',', ':'), ensure_ascii=False))
        return mapped[old]

    def take(o):
        number = new_id(o['id'])
        raw = re.sub(r'"id":\d+', f'"id":{number}', o['_raw'], count=1)
        if o.get('liId'):
            raw = re.sub(r'"liId":\d+', f'"liId":{take_inventory(o["liId"])}', raw)
        if o.get('siIds'):
            links = [str(take_inventory(int(i))) for i in str(o['siIds']).split(',') if i]
            raw = re.sub(r'"siIds":"[^"]*"', f'"siIds":"{",".join(links)}"', raw)
        objects.append(raw)
        return number

    for o in pieces:
        take(o)
    return objects, inventories, missing


def merge_preflight(a, b):
    problems = []
    for save in (a, b):
        name = save.path.name
        if not save.full:
            problems.append(f'{name}: not a complete save file')
            continue
        if '"terraTokens":' not in save.sections[0]:
            problems.append(f'{name}: old format. Load and re-save it in the game')
    if b.full and '"openedInstanceSeed":0,' not in b.sections[0]:
        problems.append(f'{b.path.name}: close the open portal, then save')
    versions = [re.search(r'"version":"([^"]*)"', s.sections[8]) if s.full else None for s in (a, b)]
    if all(versions) and versions[0][1] != versions[1][1]:
        problems.append('The two saves are from different game versions')
    shared = a.planets() & b.planets()
    if shared:
        problems.append('Both saves have pieces on: ' + ', '.join(sorted(map(pname, shared)))
                        + '. merge.py warns that this can lose or swap crate contents.'
                        + ' Use the paste files instead')
    return problems


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('save', metavar='A')
    p.add_argument('other', metavar='B', nargs='?')
    p.add_argument('--out', help='folder for the report and output files')
    p.add_argument('--for-merge', action='store_true', help='also write cleaned A and B saves for merge.py')
    p.add_argument('--planet', type=planet_id, help='only compare this planet (name or ID)')
    p.add_argument('--near-distance', type=float, default=0.10, help='how close counts as the same spot (default 0.10)')
    p.add_argument('--strict-distance', type=float, default=1.0,
                   help='flag any two pieces this close for review (default 1.0)')
    p.add_argument('--reference', metavar='OLD', help='a known-good earlier save: flag new overlaps and lost pieces')
    p.add_argument('--keep-links', action='store_true', help='keep storage numbers that A already has (linked chests)')
    args = p.parse_args()
    if args.for_merge and not (args.other and args.out):
        p.error('--for-merge needs both A and B, plus --out')

    saves = [Save(args.save)] + ([Save(args.other)] if args.other else [])
    report, doubles = [], []
    say = report.append
    for label, s in zip('AB', saves):
        safe, check = find_doubles(s, args.near_distance)
        doubles.append(safe)
        counts = collections.Counter(o['id'] for o in s.objects)
        say(f'=== {label}: {s.path.name} ===')
        say('Placed pieces: ' + (', '.join(f'{pname(k)} {v}' for k, v in collections.Counter(
            o.get('planet') for o in s.placed).items()) or 'none'))
        say(f'Duplicate IDs: {sum(v > 1 for v in counts.values())}')
        say(f'Unreadable records: {len(s.bad)} {s.bad[:10] if s.bad else ""}')
        say(f'Identical doubles (safe to remove): {len(safe)}')
        report.extend('  ' + describe(x) for x, _ in safe)
        say(f'Doubles to check by eye: {len(check)}')
        report.extend(f'  {describe(x)} / line {k["_line"]}' for x, k in check)
        missing = [o for o in s.placed if o.get('liId') and o['liId'] not in s.inventories]
        say(f'Containers with no storage record: {len(missing)}')
        report.extend('  ' + describe(o) for o in missing)
        say('')

    outputs = {}
    if args.other:
        a, b = saves
        wanted = lambda o: args.planet is None or o.get('planet') == args.planet
        differences = []
        for source, target in ((a, b), (b, a)):
            index = Index(target.placed, args.near_distance)
            used, lonely = set(), []
            for o in filter(wanted, source.placed):
                match = next((m for m in index.near(o) if id(m) not in used and rotation(m) == rotation(o)), None)
                if match:
                    used.add(id(match))
                else:
                    lonely.append(o)
            differences.append(lonely)
        extra_a, extra_b = differences
        for title, items in (('Only in A', extra_a), ('Only in B (missing from A)', extra_b)):
            say(f'=== {title}: {len(items)} ===')
            for (planet, gid), n in sorted(collections.Counter(
                    (o.get('planet'), o['gId']) for o in items).items(), key=str):
                say(f'  {pname(planet)} {gid}: {n}')
            say('')
        unique = Index([], args.near_distance)
        pieces = []
        for o in extra_b:
            if o['gId'] != 'EscapePod' and not any(rotation(m) == rotation(o) for m in unique.near(o)):
                unique.add(o)
                pieces.append(o)
        objects, inventories, lost = only_in_b(a, b, pieces, args.keep_links)
        if lost:
            say(f'WARNING: storage records not found in B: {sorted(set(lost))}')
        outputs['B_only_objects_PASTE.txt'] = paste_lines(objects)
        outputs['B_only_inventories_PASTE.txt'] = paste_lines(inventories)

        if args.for_merge:
            problems = merge_preflight(a, b)
            say('=== merge.py pre-check ===')
            report.extend('  STOP: ' + x for x in problems)
            if not problems:
                say('  Passed. Writing merge_A.json and merge_B.json')
                for label, s, safe in zip('AB', saves, doubles):
                    outputs[f'merge_{label}.json'] = cleaned_text(s, {x['_line'] for x, _ in safe})

    review = review_text(list(zip('AB', saves)), args.strict_distance)
    if args.reference:
        old = Save(args.reference)
        review = reference_text(old, saves[0], 'A') + '\n' + review
    counts = [l for l in review.splitlines() if l.startswith('===')]
    say(f'=== Strict pass (details in {REVIEW_FILE}) ===')
    report.extend('  ' + l.strip('= ') for l in counts)
    folder = Path(args.out or '.')
    folder.mkdir(parents=True, exist_ok=True)
    (folder / REVIEW_FILE).write_bytes(review.encode('utf-8'))

    print('\n'.join(report))
    if args.out:
        folder = Path(args.out)
        folder.mkdir(parents=True, exist_ok=True)
        inputs = {s.path.resolve() for s in saves}
        outputs['report.txt'] = '\n'.join(report) + '\n'
        for name in ('merge_A.json', 'merge_B.json'):
            if (folder / name).resolve() not in inputs:
                (folder / name).unlink(missing_ok=True)
        for name, text in outputs.items():
            if (folder / name).resolve() in inputs:
                sys.exit(f'Refusing to overwrite an input file: {name}')
            (folder / name).write_bytes(text.encode('utf-8'))
        print(f'\nWrote {", ".join(outputs)} to {folder}')


if __name__ == '__main__':
    main()
