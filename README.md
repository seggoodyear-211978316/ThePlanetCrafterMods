# ThePlanetCrafterMods
The Planet Crafter Save File Editing

# Planet Crafter Save Checker

A small script that checks and compares Planet Crafter save files: doubled pieces,
missing pieces, duplicate IDs and containers with no storage record.
Needs Python 3.8 or newer and nothing else. **Back up your saves first.**

Saves are in `%USERPROFILE%\AppData\LocalLow\MijuGames\Planet Crafter`.

```
python PlanetCrafter_Checks.py MySave.json
python PlanetCrafter_Checks.py MySave.json Template.json --out results
python PlanetCrafter_Checks.py SaveA.json SaveB.json --out results --for-merge
```

## Output

| File | What it is |
|---|---|
| `report.txt` | Doubles, problems and differences |
| `B_only_objects_PASTE.txt` | Pieces (and chest contents) in B but not in A |
| `B_only_inventories_PASTE.txt` | Their storage records |
| `merge_A.json`, `merge_B.json` | Cleaned full saves, only if the pre-check passes |

To paste by hand: add `|` after the last record of A's object section (the fourth
section, counting `@` dividers), paste the objects, then do the same with the
inventories in the fifth section. Positions and planets are unchanged.

Options: `--planet Prime`, `--near-distance 0.1`, `--keep-links`
(keeps linked storage such as a shared stash).

## Using it with merge.py

`merge.py` is a separate community script by another author and is not included.
Copy `merge_A.json` and `merge_B.json` into the save folder and enter those names
in its settings. Don't use it on saves that have pieces on the same planet.

Unofficial fan tool, not affiliated with Miju Games. Use at your own risk.
