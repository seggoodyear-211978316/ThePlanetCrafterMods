# ThePlanetCrafterMods
The Planet Crafter Save File Editing
 
## Planet Crafter Save Checker V3 Strict OverLap Pass Mode!! 😂
## Now ByPass Ore On Ground!! and stuff in Orbit at -500 -500 -500!! 😂
## OutPuts REVIEW_IMMEDIATELY.txt File!! 🖖🖥️
## Comtrya!, Ad Astra Per Aspera!, "Nou ani Anquietas" or "Nos sumus Antiquitas"!! 


Every run also writes `REVIEW_IMMEDIATELY.txt`, listing pieces that overlap. 
Use `--strict-distance 1.0` to change how close counts. To compare against a 
known-good earlier save, add `--reference OldSave.json`; this also lists new 
building overlaps, missing pieces and missing stored items.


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
 
`PlanetCrafter_Checks_v2.py` (Tinker Tom Railroad Version 2) takes the same commands, with extra
ignore rules and footprint sizes for tinkering.

## Launcher

`Launcher.ps1` is a menu for these scripts. Keep it in the same folder as them, then run:

```
powershell -ExecutionPolicy Bypass -File .\Launcher.ps1
```

| Option | Does |
|---|---|
| 1 / 7 | Check or compare saves (original / V2) |
| 2 | Merge two saves |
| 3 | List or combine unlocks |
| 4 | Copy a base between saves |
| 5 | Find, split or extract |
| 6 | Open the save folder |
| 8 / 9 | Remove / restore a base |
| 0 | Exit |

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
If your copy has the command-line edit, `python merge.py First.json Second.json` also works.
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


## PlanetCrafter_Remove_Base.py

Takes pieces out of a save and keeps them in a side file, so you can put them back later. It never changes the save you give it. It always writes a new one.

### Before you start

1. Close the loaded save in game.
2. Put a **copy** of your save in the same folder as the script.
3. Open PowerShell in that folder.

### Remove a base

```powershell
python PlanetCrafter_Remove_Base.py remove SaveB.json Test.json --planet Magnetaris
```

| Word | Meaning |
|---|---|
| `remove` | take pieces out |
| `SaveB.json` | the save to read (not changed) |
| `Test.json` | the new save to write |
| `--planet Magnetaris` | which planet (required) |

You get two files:

- `Test.json`: the save without those pieces. Copy this one into the game's save folder.
- `Test.parts.json`: the removed pieces. **Keep it with the script, not in the save folder.**

Planets: `Prime`, `Humble`, `Skeo`, `Selenea`, `Toxicity`, `Magnetaris`, `Aqualis`.

This removes every placed piece on that planet that the options select, plus what's stored in them.
Your backpack, equipment and three stashes (storages 3 to 7) are left alone.

### Remove only part of it

Half:

```powershell
python PlanetCrafter_Remove_Base.py remove SaveB.json Half1.json --planet Magnetaris --part 1/2
```

`--part 2/2` is the other half. `1/4` to `4/4` are quarters. The pieces are split by position, west-to-east by the `x` number.

A box (low and high for x, then y, then z):

```powershell
python PlanetCrafter_Remove_Base.py remove SaveB.json Box.json --planet Magnetaris --box=700,800,350,420,400,460
```

Keep the `=` after `--box`, so negative numbers work.

### Put it back

```powershell
python PlanetCrafter_Remove_Base.py restore Test.json Back.json --parts Test.parts.json
```

| Word | Meaning |
|---|---|
| `restore` | put pieces back |
| `Test.json` | the save to add them to |
| `Back.json` | the new save to write |
| `--parts Test.parts.json` | the side file from the remove step |

If you played `Test.json` in game first, copy the newer version from the save folder and restore into that.

### Finding what stops a save from loading

1. Remove one planet and load the result. If it loads, the problem was probably in what you removed. If not, try another planet.
2. On that planet, run `--part 1/2` and `--part 2/2` as two separate files, each from the original save.
3. The one that loads had the problem piece taken out.
4. Split that range again: after `1/2`, try `1/4` and `2/4`. After `2/2`, try `3/4` and `4/4`. Then `1/8`, and so on.

### Messages you might see

| Message | What to do |
|---|---|
| `Output must be a new file.` | Pick a new output name, or delete the old test file. |
| `... .parts.json already exists.` | Pick a new output name. Don't delete a parts file you haven't restored. |
| `remove needs --planet` | Add `--planet` and a name. |
| `restore needs --parts` | Add `--parts` and the side file. |
| `... already in the save. Nothing written.` | Those pieces were already put back. |

Restored records go to the end of the list, so the file is not identical to the original, though the records are.

### Copy world records (veins, elevators, loose junk)

`remove`, `restore` and Copy Base don't carry these, because they have no planet or position and aren't stored in anything.

```
python PlanetCrafter_Remove_Base.py world Source.json New.json --into Target.json
```

`Source.json` has the records, `Target.json` is the save missing them, and `New.json` is written. Both must be the same world. It adds missing records only. With `--update`, records in both saves also take the values from `Source.json`, such as vein amounts.


## Blank planet headers

The planet header is the section right after the first `@` in a save. It holds one line per planet. The Remove Base tool doesn't change it, so edit it by hand.

### All planets, starting from zero

```
{"planetId":"Prime","unitOxygenLevel":0.0,"unitHeatLevel":0.0,"unitPressureLevel":0.0,"unitPlantsLevel":0.0,"unitInsectsLevel":0.0,"unitAnimalsLevel":0.0,"unitPurificationLevel":0.0,"unitMagneticStabilizationLevel":0.0,"specificUnlocks":false}|
{"planetId":"Humble","unitOxygenLevel":0.0,"unitHeatLevel":0.0,"unitPressureLevel":0.0,"unitPlantsLevel":0.0,"unitInsectsLevel":0.0,"unitAnimalsLevel":0.0,"unitPurificationLevel":0.0,"unitMagneticStabilizationLevel":0.0,"specificUnlocks":false}|
{"planetId":"Selenea","unitOxygenLevel":0.0,"unitHeatLevel":0.0,"unitPressureLevel":0.0,"unitPlantsLevel":0.0,"unitInsectsLevel":0.0,"unitAnimalsLevel":0.0,"unitPurificationLevel":0.0,"unitMagneticStabilizationLevel":0.0,"specificUnlocks":false}|
{"planetId":"Aqualis","unitOxygenLevel":0.0,"unitHeatLevel":0.0,"unitPressureLevel":0.0,"unitPlantsLevel":0.0,"unitInsectsLevel":0.0,"unitAnimalsLevel":0.0,"unitPurificationLevel":0.0,"unitMagneticStabilizationLevel":0.0,"specificUnlocks":false}|
{"planetId":"Skeo","unitOxygenLevel":0.0,"unitHeatLevel":0.0,"unitPressureLevel":0.0,"unitPlantsLevel":0.0,"unitInsectsLevel":0.0,"unitAnimalsLevel":0.0,"unitPurificationLevel":0.0,"unitMagneticStabilizationLevel":0.0,"specificUnlocks":false}|
{"planetId":"Toxicity","unitOxygenLevel":0.0,"unitHeatLevel":0.0,"unitPressureLevel":0.0,"unitPlantsLevel":0.0,"unitInsectsLevel":0.0,"unitAnimalsLevel":0.0,"unitPurificationLevel":0.0,"unitMagneticStabilizationLevel":0.0,"specificUnlocks":false}|
{"planetId":"Magnetaris","unitOxygenLevel":0.0,"unitHeatLevel":0.0,"unitPressureLevel":0.0,"unitPlantsLevel":0.0,"unitInsectsLevel":0.0,"unitAnimalsLevel":0.0,"unitPurificationLevel":0.0,"unitMagneticStabilizationLevel":0.0,"specificUnlocks":false}
```

### Rules

- Every line ends with `|` except the last one.
- Keep the `@` above and below the section.
- To bring back your progress, copy the planet's line from a backup instead of using zeros.
- `specificUnlocks` is `true` for some planets in your Master (Humble and Aqualis). Keep the value from your backup if you have one.

### The long number

Your blank save has `-3.4028234663852887e38` for `unitPurificationLevel` and `unitMagneticStabilizationLevel`. It appears to mean "no value". The lines above use `0.0` instead. Setting it to `0` is something you do all the time: the game usually corrects it as things change on the planet, such as the magnetic anomalies on Magnetaris. The value for a fully restored magnetic field is not known yet.

## Unofficial

Unofficial fan tool, not affiliated with Miju Games. Use at your own risk.

## Comtrya!, Ad Astra Per Aspera!, "Nou ani Anquietas" or "Nos sumus Antiquitas"!!
## 🖖🖥️😂
