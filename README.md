# ThePlanetCrafterMods
The Planet Crafter Save File Editing
 
## Planet Crafter Save Checker
 
A small script that checks and compares Planet Crafter save files: doubled pieces,
missing pieces, duplicate IDs and containers with no storage record.
Needs Python 3.8 or newer and nothing else. **Back up your saves first.**
 
Saves are in `%USERPROFILE%\AppData\LocalLow\MijuGames\Planet Crafter`.
 
```
python PlanetCrafter_Checks.py MySave.json
python PlanetCrafter_Checks.py MySave.json Template.json --out results
python PlanetCrafter_Checks.py SaveA.json SaveB.json --out results --for-merge
```
 
### Output
 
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
 
### Using it with merge.py
 
`merge.py` is a separate community script by another author and is not included.
Copy `merge_A.json` and `merge_B.json` into the save folder and enter those names
in its settings. Don't use it on saves that have pieces on the same planet.
 
### Known issue with merge.py
 
merge.py version 9 can crash on newer saves at the `specificUnlocks` field. Adding
`.split(',')[0]` to the end of both `unitMagneticStabilizationLevel =` lines lets it
finish, but the merged file loses `specificUnlocks`. Keep your backups.
 
## Other scripts
 
**PlanetCrafter_Copy_Base.py** copies placed pieces and chests from one save into a new file.
 
```
python PlanetCrafter_Copy_Base.py source.json dest.json out.json --from Prime --to Humble
```
 
Chests arrive empty unless you add `--contents`. Copying to a different planet has not
been tested in game, and the destination should already have visited that planet.
 
**PlanetCrafter_Claude_helper.py** is an earlier draft kept for reference. It is a set of
functions to import, not a script that prints a report, and some are hardcoded to one base.
 
**PlanetCrafter_Tools.py** helps you find, separate and copy pieces without searching
save files by hand. Keep it in the same folder as `PlanetCrafter_Checks.py`.
It never changes your input files.

```
python PlanetCrafter_Tools.py find 1182.5,-1018,1029.4 Save1.json Save2.json
python PlanetCrafter_Tools.py split MySave.json --out parts
python PlanetCrafter_Tools.py extract Source.json --dest MySave.json --out parts --planet Aqualis
```

- `find` lists the pieces at or near a spot, including above and below, in any number of saves.
- `split` writes one paste file of placed pieces per planet, without chest contents.
- `extract` writes paste files for chosen pieces and their chest contents, numbered so
  they don't clash with your destination save. Narrow it with `--planet`, `--types` or
  `--box`, or move pieces to another planet with `--to`.

Back up your saves first, and try pasted results on a copy. The `--to` and `--box`
options have not been tested, and pasted results have not been checked in game.

Unofficial fan tool, not affiliated with Miju Games. Use at your own risk.
