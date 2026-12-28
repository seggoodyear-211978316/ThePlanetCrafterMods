# ThePlanetCrafterMods
The Planet Crafter Save File Editing
 
## Planet Crafter Save Checker V3 Strict OverLap Pass Mode!! 😂
## Now ByPass Ore On Ground!! and stuff in Orbit at -500 -500 -500!! 😂
## OutPuts REVIEW_IMMEDIATELY.txt File!! 🖖🖥️
## Comtrya!, Ad Astra Per Aspera!, "Nou ani Anquietas" or "Nos sumus Antiquitas"!! 


```
Every run also writes `REVIEW_IMMEDIATELY.txt`, listing pieces that overlap. 
Use `--strict-distance 1.0` to change how close counts. To compare against a 
known-good earlier save, add `--reference OldSave.json`; this also lists new 
building overlaps, missing pieces and missing stored items.
```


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
 
## merge.py (unofficial fork)
 
`merge.py` combines two save files. The original is by **Nicki0**, from
[mcnicki2002/PlanetCrafterMods](https://github.com/mcnicki2002/PlanetCrafterMods/tree/main/MergeSaveFiles),
and is licensed under Apache-2.0 (see `LICENSE-merge.txt`). That license covers `merge.py`;
the MIT license in this repository does not. This unofficial fork was repaired by Claude
(Anthropic's AI) from my idea and direction.

Changes from version 9:
 
- No longer crashes on the `specificUnlocks` field, and keeps it in the merged save.
- The `-3.4028234663852887e38` "no value" marker no longer overwrites or swallows a
  real Purification or Magnetic Stabilization number.
 
To use it, put your two saves in the save folder, set `primaryFileName` and
`secondaryFileName` near the middle of the script, then run `python merge.py`.
Read the notes at the top of the script first. It writes a new `-merged.json` file.
 
It is meant for saves that haven't visited each other's planets. It can be used with
`merge_A.json` and `merge_B.json` from the checker, but not on saves that have pieces
on the same planet. The fork has been tested on the files, not yet in game.
 
## Planet Crafter Unlocks
 
**PlanetCrafter_Unlocks.py** writes a categorized list of the unlocked blueprints in your
saves, and can copy them into another save. Written by Claude from my idea.
 
```
python PlanetCrafter_Unlocks.py Save1.json Save2.json
python PlanetCrafter_Unlocks.py Save1.json Save2.json --into Merged.json
```
 
- The first command writes `unlocks_list.txt`, including each planet's `specificUnlocks` flag.
- `--into` also writes `Merged-unlocks.json` with the combined unlocks. If any listed
  save has a planet's flag set to `true`, it stays `true`.
 
Your input files are not changed.
 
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


# Blank planet headers

The planet header is the section right after the first `@` in a save. It holds one line per planet. The Remove Base tool doesn't change it, so edit it by hand.

## All planets, starting from zero

```
{"planetId":"Prime","unitOxygenLevel":0.0,"unitHeatLevel":0.0,"unitPressureLevel":0.0,"unitPlantsLevel":0.0,"unitInsectsLevel":0.0,"unitAnimalsLevel":0.0,"unitPurificationLevel":0.0,"unitMagneticStabilizationLevel":0.0,"specificUnlocks":false}|
{"planetId":"Humble","unitOxygenLevel":0.0,"unitHeatLevel":0.0,"unitPressureLevel":0.0,"unitPlantsLevel":0.0,"unitInsectsLevel":0.0,"unitAnimalsLevel":0.0,"unitPurificationLevel":0.0,"unitMagneticStabilizationLevel":0.0,"specificUnlocks":false}|
{"planetId":"Selenea","unitOxygenLevel":0.0,"unitHeatLevel":0.0,"unitPressureLevel":0.0,"unitPlantsLevel":0.0,"unitInsectsLevel":0.0,"unitAnimalsLevel":0.0,"unitPurificationLevel":0.0,"unitMagneticStabilizationLevel":0.0,"specificUnlocks":false}|
{"planetId":"Aqualis","unitOxygenLevel":0.0,"unitHeatLevel":0.0,"unitPressureLevel":0.0,"unitPlantsLevel":0.0,"unitInsectsLevel":0.0,"unitAnimalsLevel":0.0,"unitPurificationLevel":0.0,"unitMagneticStabilizationLevel":0.0,"specificUnlocks":false}|
{"planetId":"Skeo","unitOxygenLevel":0.0,"unitHeatLevel":0.0,"unitPressureLevel":0.0,"unitPlantsLevel":0.0,"unitInsectsLevel":0.0,"unitAnimalsLevel":0.0,"unitPurificationLevel":0.0,"unitMagneticStabilizationLevel":0.0,"specificUnlocks":false}|
{"planetId":"Toxicity","unitOxygenLevel":0.0,"unitHeatLevel":0.0,"unitPressureLevel":0.0,"unitPlantsLevel":0.0,"unitInsectsLevel":0.0,"unitAnimalsLevel":0.0,"unitPurificationLevel":0.0,"unitMagneticStabilizationLevel":0.0,"specificUnlocks":false}|
{"planetId":"Magnetaris","unitOxygenLevel":0.0,"unitHeatLevel":0.0,"unitPressureLevel":0.0,"unitPlantsLevel":0.0,"unitInsectsLevel":0.0,"unitAnimalsLevel":0.0,"unitPurificationLevel":0.0,"unitMagneticStabilizationLevel":0.0,"specificUnlocks":false}
```

## Rules

- Every line ends with `|` except the last one.
- Keep the `@` above and below the section.
- To bring back your progress, copy the planet's line from a backup instead of using zeros.
- `specificUnlocks` is `true` for some planets in your Master (Humble and Aqualis). Keep the value from your backup if you have one.

## The long number

Your blank save has `-3.4028234663852887e38` for `unitPurificationLevel` and `unitMagneticStabilizationLevel`. It appears to mean "no value". The lines above use `0.0` instead. Setting it to `0` is something you do all the time: the game usually corrects it as things change on the planet, such as the magnetic anomalies on Magnetaris. The value for a fully restored magnetic field is not known yet.

## Unofficial

Unofficial fan tool, not affiliated with Miju Games. Use at your own risk.
