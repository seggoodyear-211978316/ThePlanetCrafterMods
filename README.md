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
 
Unofficial fan tool, not affiliated with Miju Games. Use at your own risk.
