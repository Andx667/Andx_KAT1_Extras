# Andx KAT1 Extras: plan

## Decisions
- An addon of its own (Andx) that depends on Andx' KAT1 and holds its niche vehicles, such as tipper and decontamination truck
- Needs KAT1 2.0.0, the version with Andx Core. Before that is released nothing here can be published
- The tipper carries no load, neither supplies nor sand or gravel: only the bed tips (Andx, 2026-12-31)
- The 10 t with crane goes into the KAT1 mod, not here (Andx, 2026-12-31)

## Steps
1. Tipper: the model stands (`model/tipper.py`). Export next: the cab, with its detail levels, both UV sets and materials (`@Front`, `@Cab`, pictures), comes from `../kat1_dev/model/export/kat1_export_7t.blend`, so its textures stay in the KAT1 mod. Frame, stowage box and bed get a sheet of their own. Bed, boards, rear board, cylinder stages and prop are parts of their own on bones, with colliders that move along. Then prefab from `KAT1_7t_Base`, controls on the dashboard, tests in the game
2. Decontamination truck: in the game as decoration. Next: lettering of the panel, server test

## Tipper 7 t ("Lkw 7t mil gl Kipper", type 453)
6x6 with winch and a three-way tipping bed by Meiller, 1977 to 1985, 693 built. Trucks of the engineers for sand, gravel and earth, also for up to two pontoons.

| | |
| --- | --- |
| Length / width / height | 8.07 / 2.50 / 2.88 m |
| Wheelbase | 3.80 + 1.40 m |
| Bed inside | 4.20 x 2.30 m |
| Height of the bed, empty / laden | 1.72 / 1.50 m |
| Empty / payload / gross | 11.9 / 7.0 / 19.2 t, MLC 20 |
| Tipping angle to the rear / side | 50 / 50 degrees, with slabs 39 |
| Winch | Rotzler, 40 m, 6.2 t |
| Tyres | 14.00 R 20 |

- The rear board can be taken off and stowed at the front board
- The bed rests on one telescopic cylinder in the middle, with a prop rod beside it (102, 103). Boards are profiled steel and swing at the top or bottom
- Against the KAT1's 7 t flatbed: other bed and subframe, spare wheel upright behind the cab on the right (020, 090), stowage box across behind the cab (120, 140, 141)
- **Can come from the KAT1 mod:** cab, engine bay, chassis, wheels, lamps, winch, MG3 on the roof (112, 115), covers

**Controls:** on the dashboard, for the driver (Andx: at the side only if the real one has a panel there). None of the 102 detail photos shows one: the box on the right holds the fire extinguisher (082, 135), beside it are jerrycans, holders and the air dryer (070, 106), on the left the ladder and the silencer (068, 116, 145). No photo shows the dashboard of a tipper, so its switches are a guess.

**In the game:** tipping to the rear and to both sides, only while standing; state on the server. No load of its own.

**To be found out:** what happens to soldiers and loose objects on the bed when it tips, centre of mass while the bed is up, colliders of a bed that turns about three axes.

## Decontamination truck 7 t with HEP 70
"Dekontaminationsausstattung HEP, verlastbar auf LKW 7to gl": equipment for a main decontamination site (HEP, Haupt-Entstrahlungs-, Entseuchungs-, Entwesungs- und Entgiftungsplatz), carried on the 7 t flatbed. In use since the 1980s, also for fire fighting and as water transport; six went to Ukraine in 2022. Its successor TEP 90 stands on an Iveco Trakker, not on a KAT1.

| | |
| --- | --- |
| Tanks | 2 x 1,500 l |
| Pumps | portable pumps TS 4/5, two according to the board in photo 001 |
| Also | water heater, mixing system, mixer Z4, container of 60 l, hoses |
| Bed inside | 5.61 x 2.376 m |
| Gross weight | 16,780 kg |

- **Can come from the KAT1 mod:** the whole truck, the bed with its boards
- New: tanks, heater, pumps, hoses, racks. All of it stands open once the boards are down (026 to 039 left, 045 to 063 right)

**In the game:** the equipment is decoration only, without any function of its own. What it can do is decided later (Andx, 2026-12-31). Canvas, boards and seats are those of the 7 t.

## Estimates
**Tipper, measured** with the cameras of photos 017, 012, 005 and 006, solved from wheels and cab of the KAT1 (3 to 5 pixels off, about 3 cm): length and height of the bed, boards, their hinges, stowage box, silencer, mudflaps, guard plate over the front board.

**Tipper, estimated:** the frame ends at y -3.66, 0.95 m before that of the 7 t flatbed (from the coupling and the mudflaps). Pivot to the rear at y -3.70, z 1.33 (from 020 and 035, whose cameras are 8 pixels off; the place agrees with 067), pivots to the sides at x 0.86 of the same height. Cylinder at y -1.95 with three moving stages of 0.5 m: their number follows from the 50 degrees, photos show two of them. Parts below the stowage box, position of the prop rod, thickness of sheets.

**Differs from the data:** to the sides the bed tips 40 degrees instead of 50. With more its edge would meet tyres and fire extinguisher of the model; `tipper_contacts.py` finds nothing touching up to 50 degrees to the rear and 40 to the sides.

**Decontamination equipment, measured** in 062 and 063, which look straight at the right side, with the middle post of the bed as scale. Both agree to 2 or 3 cm where they overlap: tank racks, hose racks, jerrycans, couplings, panel, stack.

**Decontamination equipment, estimated:** the left side (011, 034, 026, 036: heights and order from the photos, depth guessed; the cameras of 011 and 034 are up to 30 pixels off). Section of the tanks (1.47 x 1.20 m, from their volume and 039). Height of the walkways. Place of the second pump behind the hose racks, size and place of the water heater, of which only the top shows. Mixer: one of the two, stands at the rear on the left.

**Tested** (31 December 2026, Workbench): fits under the canvas, shows with canvas and side boards down, wreck, driving at 16,780 kg (48 km/h after 11 s, the empty flatbed 55; leans at most 4.7 degrees in bends), no script errors. Not tested: saving, server, trailers behind it.

**Left out**, because it lies in one set of photos only: rolled hose, bags, green box, everything on the ground (Andx, for all vehicles).

The year range and number of the tipper come from one source each, the number of pumps differs between sources.
