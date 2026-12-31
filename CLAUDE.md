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
7. Red Crystal on every public picture, never the red cross. No company logos: leave out the lettering of MAN, Meiller and Kärcher.

## State
Only the base is there: project file, remote control for Workbench (port 5800), plan and sources. Build scripts, guide and Workshop texts follow with the first vehicle, after the pattern of `../Andx_Trailers`.
