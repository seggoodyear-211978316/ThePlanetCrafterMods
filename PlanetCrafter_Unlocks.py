"""List unlocks and put them back after merge.py.
  python PlanetCrafter_Unlocks.py Save1.json Save2.json                      (list only)
  python PlanetCrafter_Unlocks.py Save1.json Save2.json --into Merged.json   (also restore)
Inputs are never changed. Restored copy: <Merged>-unlocks.json"""
import re, sys

GROUPS = re.compile(r'("unlockedGroups":")([^"]*)(")')
PLANET = re.compile(r'\{"planetId":[^{}]*\}')
CATS = [("Rockets / rods", r"^Rod-|^Rocket"), ("Machines and drones", r"Extractor|Drone|Crafter|Teleporter|Trade|Recycling|Destructor|Collector|Purification|TreePlanter|Hologram|Server|Explosive"),
        ("Gear and chips", r"MultiTool|Boots|Jetpack|Chip|Compass|Flare|Vehicle"),
        ("Building", r"^[Pp]od|Wall(?!Water)|wall|Foundation|Fence|Container"),
        ("Decor and furniture", r".")]

def read(p):
    with open(p, encoding="utf-8", newline="") as f:
        return f.read()

def pid(rec):
    return re.search(r'"planetId":"?([^",}]+)', rec).group(1)

def main():
    args = sys.argv[1:]
    into = None
    if "--into" in args:
        i = args.index("--into"); into = args[i + 1]; del args[i:i + 2]
    if not args:
        sys.exit(__doc__)
    groups, flags = [], {}
    for p in args:
        text = read(p)
        m = GROUPS.search(text)
        for g in (m.group(2).split(",") if m else []):
            if g and g not in groups:
                groups.append(g)
        for rec in PLANET.findall(text):
            f = re.search(r'"specificUnlocks":(true|false)', rec)
            if f:  # true in any save wins
                flags[pid(rec)] = "true" if "true" in (f.group(1), flags.get(pid(rec))) else "false"
    left, out = list(groups), ["UNLOCKS from: " + ", ".join(args)]
    for name, rx in CATS:
        hit = [g for g in left if re.search(rx, g)]
        left = [g for g in left if g not in hit]
        out += ["", "%s (%d)" % (name, len(hit))] + ["  " + g for g in sorted(hit)]
    out += ["", "specificUnlocks per planet"] + ["  %s: %s" % kv for kv in flags.items()]
    with open("unlocks_list.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("Wrote unlocks_list.txt:", len(groups), "unlocks,", len(flags), "planet flags")
    if not into:
        return
    text = read(into)
    m = GROUPS.search(text)
    if not m:
        sys.exit("No unlockedGroups in " + into)
    have = [g for g in m.group(2).split(",") if g]
    have += [g for g in groups if g not in have]
    text = GROUPS.sub(lambda x: x.group(1) + ",".join(have) + x.group(3), text, count=1)
    done = []
    def fix(x):
        rec = x.group(0); k = pid(rec)
        if k not in flags:
            return rec
        done.append(k)
        rec = re.sub(r',"specificUnlocks":(true|false)', "", rec)
        return rec[:-1] + ',"specificUnlocks":' + flags[k] + "}"
    text = PLANET.sub(fix, text)
    new = re.sub(r"\.json$", "", into) + "-unlocks.json"
    with open(new, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print("Wrote", new, "-", len(have), "unlocks,", len(done), "planet flags restored")

main()
