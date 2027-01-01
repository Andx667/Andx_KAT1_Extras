# Andx KAT1 Extras (Andx_KAT1Extras)

Arma Reforger mod: rare versions of the KAT1, on the chassis and cab of Andx' KAT1. Own project of Andx.

- **Prefix** `Andx_KAT1Extras`, addon ID in `addon/addon.gproj`, seed for resource IDs `Andx_KAT1Extras:`. Never change them after the first release
- **Hard dependencies**: Andx' KAT1 (`A006DFB3BF480ADF`, `../kat1_dev`) from 2.0.0, the version that uses Andx Core (`FF96AC6B3F21D326`, `../Andx_Core`), and the Bundeswehr Mod (`59673B087BFF710C`). Refer to their files, never copy them
- **What belongs here:** niche vehicles. Common trucks belong in the KAT1 mod, what several mods need in Andx Core, trailers in Andx Trailers
- **Read first**: `model/PLAN.md`, then `../kat1_dev/CLAUDE.md` (build, how the truck fits together, lessons) and `../Andx_Core/CLAUDE.md`

## Goals (Andx, for all of their mods)
- Highest possible quality in textures, models and features, without forgetting user experience and actual playability.
- Where feasible, choose the server authoritative solution: the server decides and simulates, clients send inputs and show the result.

## Rules
1. `addon/` is the only part that gets published. Never publish test helpers.
2. Never edit generated files, change the script that writes them.
3. Reference photos are for measuring only: not in git, not published. Add every new one to `model/refs/SOURCES.md`.
4. Mark guesses in `model/PLAN.md` under estimates. Say what was tested and how. The plan is no diary: when a step is done, remove it there, keep lessons here and leave the history to git.
5. Commit, push, merge or publish only when asked. Every release is a GitHub release first, then the same commit goes on the Workshop under the same version number. KAT1 2.0.0 and Andx Core have to be on the Workshop before.
6. Changes that players notice also belong in `docs/`, `README.md` and `workshop/`, in English only.
7. Red Crystal on every public picture, never the red cross. No company logos: leave out the lettering of MAN, Meiller, Kärcher and Atlas.

## State
Base (project file, remote control for Workbench on port 5800, plan, sources), tipper, decontamination truck and crane truck in the addon. Guide (`docs/`, `zensical.toml`) and Workshop texts are written. Version and changes: `workshop/changelog.txt`.

## Release
GitHub first, then the same commit on the Workshop under the same number. Only when asked.
1. Changes at the top of `workshop/changelog.txt`, merge into `main`. `validate` the scripts for every platform (`validate PC`, `XBOX`, `PS4`, `PS5`), server test with every vehicle.
2. GitHub release: tag `v1.2.3`, title `1.2.3`, text from the changelog.
3. Check out the tag. The KAT1 it is built with has to be the version on the Workshop: point `ANDX_KAT1` to a folder with that release if `../kat1_dev` is on something else. `start`, `import`, `check`. Go on only if it says `ready to publish`: git holds no built models and textures, and Workbench publishes an empty mod without a warning.
4. KAT1 2.0.0 or newer has to be on the Workshop. Publish with the texts from `workshop/`, then `check package`, and compare version and size on the Workshop page.

## Build
1. `blender -b --factory-startup -P model/tipper.py`: the tipper, `tipper.blend`. Takes chassis and cab from `../kat1_dev/model/kat1_7t.blend`, which has to be built there first
2. `blender -b model/tipper.blend -P model/tipper_contacts.py`: moving parts that touch something. Run it after every change to bed, frame or stowage box
3. `blender -b model/tipper.blend -P model/tipper_pictures.py -- [names] [tip=50] [side=40]`: renders from the places of the photos and free ones
4. `blender -b --factory-startup -P model/decon.py`: the decontamination equipment, `decon.blend`, with the 7 t around it for pictures only. `model/decon_pictures.py` renders it (cameras of the solved photos in `decon_cameras.txt`), `model/decon_fit.py` checks that it fits under the canvas and into the bed
5. `blender -b --factory-startup model/decon.blend -P model/export_decon.py`: detail levels, colliders, burnt model, `export/hep_export.blend`
6. `blender -b --factory-startup model/export/hep_export.blend -P model/bake_surface.py -- hep`: always after 5, close Workbench first
   Tipper: the same with `tip`: `model/tipper.blend` and `model/export_tipper.py` (reads the finished `KAT1_7t_Body.fbx` of the KAT1), `export/tip_export.blend`, `-- tip`. `-- lamps` after the export writes only the glowing copies of the rear lamps
   Crane: `model/crane.py`, `crane_contacts.py` (`-- fold|lift|turn`), `crane_pictures.py`, `export_crane.py`, `export/crn_export.blend`, `-- crn`, sheet `CRN`
7. `python model/make_surfaces.py [Green] [HEP] [TIP] [TIPBed] [Wreck]`: textures, needs numpy and Pillow; `HEP`, `TIP` and `TIPBed` after 6
8. `python tools/build_addon.py`, then `python tools/workbench.py start`, `import`, `check`. The test tool is that of the KAT1 mod. `python model/game_pictures.py [previews] [decon] [tipper] [crane] [workshop] [crane_shop]` takes the pictures

**Decontamination truck:** the truck is the 7 t of the KAT1 mod without a change, so the equipment is a load of its own on its bed. It has to stay clear of canvas, posts, boards and tailgate.

**Crane truck:** the 10 t of the KAT1 mod without a change, the crane is a load of its own in the slot `Load`, folded and without function. `model/crane_pose.py` is the only place for joints, limits and folded values: model, pictures, contact check and export read it. The export stops if the bones do not agree with `pose()`. What controls still need stands in the plan. `folded()` is also what the game shows, so check contacts after every change to it.

**Tipper:** the cab is cut out of the KAT1's finished model with its detail levels, both UV sets and materials (`Front`, `Cab`, pictures), so it needs no textures here. What lies on `Truck7` and `Bed7` there comes from `tipper.blend`, on the sheets `TIP` and `TIPBed`; the driver's door is half and half. First UV set as on the KAT1 (`TIP` in `camo_pattern.py`), so the camouflage goes on from cab to bed. After a change to the 7 t in the KAT1 mod run the export and the bake again.
- Bones: `v_tip_rear`, `v_tip_left`, `v_bed` one below the other, each with its axis. Rear board and open side boards hang on the same signal with the opposite angle. Bones of the KAT1 that have no part here stay, because its prefab moves them
- `Andx_KAT1ExtrasTipperComponent`: the server decides way and direction, every computer moves the bed at the same pace. The cylinder does not turn evenly: its way comes as a table from the export (`manifest.json`, `tipper`)
- Prefab: child of `KAT1_7t_Base` with another model; rear lamps, plate, winch and coupling moved. The tailgate action of the 7 t points to a place that does not exist

Server test: `pwsh -File ../kat1_testserver/run_mod.ps1 -Car tipper` (or `decon`, `crane`), start Workbench once before, or the list of resources (`resourceDatabase.rdb`) lacks new prefabs and the client stops while it joins.

## Lessons
- White lettering smaller than 8 cm² shares one place on the largest white label of its sheet (`PRINT` in `bake_surface.py`): on places of its own it had two or three pixels and lost its colour. Strokes on a flat sheet are single faces 1 mm above it, thin blocks flicker, and `mesh()` turns single faces as it likes: build them directly.
- A flat panel in a slanted photo: a homography from its four corners gives every place on it to about 5 mm.
- An export that stops can do so without a message: look for `EXPORT DONE`.
- Parts of the KAT1 are partly curves (ladder, mirror arms, pipes): take meshes and curves, or half of the small parts are missing.
- Stages of a cylinder have to overlap at full stroke: the contact check shows it, stages that no longer touch have come apart.
