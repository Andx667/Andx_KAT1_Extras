# Andx KAT1 Extras: plan

## Decisions
- An addon of its own (Andx) that depends on Andx' KAT1 and holds its niche vehicles, such as tipper and decontamination truck
- Needs KAT1 2.0.0, the version with Andx Core. Before that is released nothing here can be published
- The tipper carries no load, neither supplies nor sand or gravel: only the bed tips (Andx, 2026-12-31)
- The 10 t with loading crane (type 464) comes here too, not into the KAT1 mod: in the game a crane is of very limited use (Andx, 2026-12-31)

## Steps
1. Tipper: in the game, tips to the rear and to both sides. Next: a look at it on rough ground and with several players
2. Decontamination truck: in the game as decoration, tested on a server
3. 10 t with loading crane: model with all joints, folded, without function. Next: controls, see "Controls later" below, once Andx decides what the crane shall do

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

**Controls:** on the dashboard, for the driver (Andx: at the side only if the real one has a panel there). None of the 102 detail photos shows one: the box on the right holds the fire extinguisher (082, 135), beside it are jerrycans, holders and the air dryer (070, 106), on the left the ladder and the silencer (068, 116, 145). No photo shows the dashboard of a tipper, so its switches are a guess: a small box with three levers and a lamp on the ledge below the grab bar.

**In the game:** the driver tips to the rear (50 degrees in 15 s) or to a side (40 degrees in 12 s) with the engine running and the truck standing, stops the bed anywhere and lowers it, also with the engine off. A side board goes down before its side is tipped and closes again if it was shut. The rear board swings out by its own weight. Faster than 3 m/s (11 km/h) the bed comes down by itself. Side boards also open by hand while the bed rests. No load of its own.

Soldiers standing on the bed are lifted with it, stay upright and do not slide: tipped to the rear one ended on the stowage box, tipped to a side one stayed on the bed.

**Tested in the Workbench:** all three directions, stop, lowering, refused without engine, boards that open and close by themselves, colliders that move with the bed, the bed coming down while driving, lamps, plate, wreck. To the right also on a slope of Arland. **On a server with one client:** 408 bones and switches agree, 85 m driven with a coupled MiV 85. **Not tested:** saving and loading, rough ground, several players.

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

## 10 t with loading crane ("Lkw 10t mil gl mit Ladekran", type 464)
8x8 with the Atlas AK 3006 BW 19 on the bed, right behind the first board on the left side, two outriggers below it. Loads and unloads itself and others.

| | |
| --- | --- |
| Length / width / height | 10.12 / 2.50 / 3.00 m |
| Bed inside | 7.11 x 2.38 m |
| Empty / payload / gross | 15.4 / 10.0 / 25.4 t, MLC 25/15 |
| Reach and load, from the plate on the boom | 1.92 m 3.0 t, 3.18 m 1.79 t, 4.46 m 1.235 t |
| Rope winch | 1.2 t |
| Crane alone | 1 t |

- **From the KAT1 mod:** the whole truck, unchanged. The crane is a load of its own in a slot, with outriggers and foot plate rack
- **In the game:** folded, decoration only (Andx, 2026-12-31). Supplies like the 10 t, without the two stacks where column and boom are: 2,000 instead of 2,500

**Tested** (1 January 2027, Workbench): spawns folded, supplies in eight stacks clear of the crane, side boards, wreck, driving at 15,400 kg, no script errors. **On a server with one client:** 472 parts and switches agree, 70 m driven with a coupled MiV 85, side boards and tailgate work. Not tested: saving, several players.

**Open from the server test**, six runs of the crane truck against five of the plain 10 t:
- The trailer's eye is 12 mm off on the client half of the time, behind the plain 10 t 5 to 7. The worst jump was 51 to 313 mm, once above the limit of 300, against 17 to 152 mm. Cause unknown
- After driving, the exhaust smoke is often there on the client and not on the server, with the plain 10 t as well: it belongs to the KAT1 mod and is only something to see

**Controls later** (Andx wants a working crane to stay an easy option): `model/crane_pose.py` holds every joint with parent, axis, limits and folded value; pictures, contact check and export use it. In the game every part hangs on a bone turned with the part, so each joint is one movement about or along one axis: `v_slew` turns about z, `v_boom` and `v_seat` about x, `v_ext_1` and `v_ext_2` slide along y, `v_leg_l` and `v_leg_r` along z. The export compares bones and `pose()`. Limits from the folded crane stand in the manifest under `crane`. Still to do then: a component with the state on the server, cylinder (`v_barrel`, `v_rod`) and ropes (`v_rope`, `v_fall`, `v_hook`, stretched) set by the same sums as in `pose()`, colliders that move (the slot merges them with the truck now), actions or a seat.

## Estimates
**Tipper, measured** with the cameras of photos 017, 012, 005 and 006, solved from wheels and cab of the KAT1 (3 to 5 pixels off, about 3 cm): length and height of the bed, boards, their hinges, stowage box, silencer, mudflaps, guard plate over the front board.

**Tipper, estimated:** the frame ends at y -3.66, 0.95 m before that of the 7 t flatbed (from the coupling and the mudflaps). Pivot to the rear at y -3.70, z 1.33 (from 020 and 035, whose cameras are 8 pixels off; the place agrees with 067), pivots to the sides at x 0.86 of the same height. Cylinder at y -1.95 with three moving stages of 0.5 m: their number follows from the 50 degrees, photos show two of them. Parts below the stowage box, position of the prop rod, thickness of sheets. Switch box on the dashboard, times of tipping (the data give none), the board that opens and closes by itself (easier for the player; on the real truck the crew does it), the place of the tactical sign on the right mudflap. Mass 11,900 kg empty, the centre of mass does not move with the bed.

**Differs from the data:** to the sides the bed tips 40 degrees instead of 50. With more its edge would meet tyres and fire extinguisher of the model; `tipper_contacts.py` finds nothing touching up to 50 degrees to the rear and 40 to the sides.

**Decontamination equipment, measured** in 062 and 063, which look straight at the right side, with the middle post of the bed as scale. Both agree to 2 or 3 cm where they overlap: tank racks, hose racks, jerrycans, couplings, panel, stack.

**Decontamination equipment, estimated:** the left side (011, 034, 026, 036: heights and order from the photos, depth guessed; the cameras of 011 and 034 are up to 30 pixels off). Section of the tanks (1.47 x 1.20 m, from their volume and 039). Height of the walkways. Place of the second pump behind the hose racks, size and place of the water heater, of which only the top shows. Mixer: one of the two, stands at the rear on the left.

**Tested** (31 December 2026, Workbench): fits under the canvas, shows with canvas and side boards down, wreck, driving at 16,780 kg (48 km/h after 11 s, the empty flatbed 55; leans at most 4.7 degrees in bends), no script errors. **On a server with one client:** 425 parts and switches agree, 76 m driven with a coupled MiV 85, canvas, boards and tailgate work. Not tested: saving, several players.

**Control panel:** places from photos 026 and 055, laid flat; both agree to about 5 mm. Legible on them: Temperatur Tank 1, Befüllung, Tank 1, Zu, Auf, Achtung!, Abgang zur, C-Kupplung and the start of Fahrzeug. **Guessed:** Heizung, Fahrzeugpumpe, Mischanlage, zur Pumpe, Ein, Notaus, the switches on the control box. The small print cannot be read and is strokes of the same length, the diagram of the pipes is simplified.

**Crane, measured** with the cameras of `_DSC5319`, `_DSC5327` and `_DSC0828`, solved from boards, posts and wheels of the KAT1 (up to 40 pixels off, 3 to 8 cm at the crane): place of the ring (0.65 m left of the middle), hinges, boom, winch, shroud, outriggers. The three agree on ring and hinges to 5 cm. Ways of the extensions from the reach plate, which fits the measured boom to 3 cm.

**Crane, estimated:** highest angle of the boom (70 degrees) and range of turning (200 to each side), way of the outriggers, folding angle of the seat (117 degrees) and how far it looks past the boom (8 degrees), foot of the cylinder, everything hidden between the beams, number and way of the hoses, bearers under the bed. The boom rests at 21 degrees instead of the measured 24, or it would touch the bracket. The hook hangs in the eye of the bracket as in 055, there with a raised boom. No photo shows it folded. Its rope brushes the underside of the boom.

**Differs from the photos:** the rack for the foot plates stands 5 cm further out, beside the cable winch of the KAT1. Atlas has no logo on it.

**Crane, contacts:** `crane_contacts.py` finds nothing touching from the folded position up to 70 degrees, all the way round at 20 degrees, with the seat in four positions, except what is named above and a boom lowered onto the side boards.

**Left out**, because it lies in one set of photos only: rolled hose, bags, green box, everything on the ground (Andx, for all vehicles).

The year range and number of the tipper come from one source each, the number of pumps differs between sources.
