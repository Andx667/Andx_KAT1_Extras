"""Write materials, import settings and prefabs of the rare KAT1 versions.

Usage: python tools/build_addon.py      after export, bake and make_surfaces.py in model/, whose manifest it reads
Every ID is derived from the file path, so a rerun never changes one. Values marked "estimate" have no source yet, see model/PLAN.md.
Files of the KAT1 mod are only referred to: their IDs are read from the meta files in ../kat1_dev.
"""
import re
import sys

from enf import A, CARGO_IDS, CORE, I, MAN, MATERIAL, emat, animation, context, guid, indent, meta, model, nl, prefab, proc, ref, REPO, ROOT, seat_actions, write

KAT1 = REPO.parent / "kat1_dev" / "addon"
PREVIEWS = "UI/Textures/EditorPreviews/KAT1_Extras"
PREVIEW = {"PC": "865CD89AB649BDB4", "XBOX_ONE": "695C2F012C2F4577", "XBOX_SERIES": "95AF36FCAEB55435", "PS4": "6A6C8AB20CB27BA5", "PS5": "59E8F4BEF772ED8F", "HEADLESS": "EFB15B79EE1CA4D1"}      # the game's settings for these pictures: sRGB, otherwise the menu shows them too bright
for tif in sorted((ROOT / PREVIEWS).glob("*.tif")):
    meta(f"{PREVIEWS}/{tif.stem}.edds", "TIFFResourceClass", f'   SourceFile "{tif.name}"', {p: f' : "{{{g}}}Configs/System/ResourceTypes/{p}/TextureEntityPreview.conf"' for p, g in PREVIEW.items()})
# ---- textures of model/make_surfaces.py
COLOR = {"PC": "EAB5DE3219F9CBA8", "XBOX_ONE": "91D862F89991BFBE", "XBOX_SERIES": "5FEAED1642ECE679", "PS4": "12273E1A0928F0C4", "HEADLESS": "BEAF5CD0C438676E"}
NORMAL = {"PC": "A968DA7F9A1E3A3E", "XBOX_ONE": "7F6A4D372443A88D", "PS4": "29DF4A6CBBABE916", "HEADLESS": "AFD658E4D0EB5FBC"}
for tif in sorted((ROOT / A / "Data").rglob("*.tif")):
    kind = tif.stem.rsplit("_", 1)[1]
    table, conf = (NORMAL, "TextureNType") if kind == "NMO" else (COLOR, "TextureColorMap") if kind == "BCR" else ({}, "")
    meta(tif.with_suffix(".edds").relative_to(ROOT).as_posix(), "TIFFResourceClass", f'   SourceFile "{tif.name}"', {p: f' : "{{{g}}}Configs/System/ResourceTypes/{p}/{conf}.conf"' for p, g in table.items()})


def kat1(path):
    """reference to a file of the KAT1 mod"""
    return re.search(r'Name ("\{[0-9A-F]{16}\}[^"]+")', (KAT1 / (path + ".meta")).read_text(encoding="utf-8"))[1]


def tex(name):
    """texture of this mod, or a whole reference to one of another mod"""
    return name if name[0] == '"' else ref(f"{A}/Data/{name}.edds")


SHARED = {"steel": ("{FA742FE6A11B2766}Assets/_SharedData/Metal/ST_Steel_Base_01_BCR.edds", "{C2AC9474786C75F8}Assets/_SharedData/Metal/ST_Steel_Base_01_NMO.edds"),
          "rubber": ("{B141E00CC94C086A}Assets/_SharedData/Rubber/ST_Rubber_Aged01_1m_BCR.edds", "{89995B9E103B5AF4}Assets/_SharedData/Rubber/ST_Rubber_Aged01_1m_NMO.edds")}      # textures of the game


def surface(sheet, seed, base, dirt, mud, rough, over, tint, **more):
    """Material with baked edges, recesses, wear and dirt, as on the KAT1. base = colour and normal/metal texture of layer 1, over = (layer, kind, colour, tiles over the sheet, roughness, metalness, strength of its grain)"""
    size = MAN["sheets"][sheet]
    uv = lambda key, scale: f'MatUVTransform "{{{guid(seed + sheet + key)}}}" {{\n  TilingU {scale:g}\n  TilingV {scale:g}\n }}'
    out = dict(DisablePriorityProbes=1, Color_1="1 1 1 1", BCR_1=tex(base[0]), NMO_1=tex(base[1]), Roughness_1=rough, UVSrcGlobalMaps='"UV set 2"', UVSrcGlobNormal='"UV set 2"', GlobalNMOMap=tex(f"KAT1Extras_{sheet}_NMO"), VFXMap=tex(f"KAT1Extras_{sheet}_VFX"), MaskMap=tex(f"KAT1Extras_{sheet}_MASK"))
    out.update(more)
    if tint:
        out["GlobalMCRMap"] = tex(f"KAT1Extras_{sheet}_MCR")
    i, kind, colour, scale, ro, metal, grain = over
    out.update({f"Enabled_{i}": 1, f"Color_{i}": colour + " 1", f"BCR_{i}": f'"{SHARED[kind][0]}"', f"NMO_{i}": f'"{SHARED[kind][1]}"', f"UVTransform_{i}": uv(f"layer{i}", scale), f"Roughness_{i}": ro, f"Metalness_{i}": metal, f"DetNormal_{i}": grain})
    out.update(UVSrcDirt='"UV set 2"', DirtOpacity=dirt, DirtLayerSharpness=0.8, DirtColor="0.16 0.135 0.1 1", DirtRoughness=1.6,
               DirtBCRMap='"{366028E90066FC57}Assets/_SharedData/Dirt/ST_Dirt_Sand_BCR.edds"', DirtMaskMap='"{B62129F4BA24B2EA}Assets/_SharedData/DetailMask/ST_Concrete_04_Mask1.edds"', DirtUVTransform=uv("dirt", round(0.7 * size, 2)),
               UVSrcMud='"UV set 2"', MudOpacity=mud, MudColor="0.11 0.098 0.08 1", MudRoughness=2, MudMetalness=0,
               MudBCRMap='"{AE37874A11911124}Assets/_SharedData/Dirt/ST_Mud_01_BCR.edds"', MudNMOMap='"{96EF3CD8C8E643BA}Assets/_SharedData/Dirt/ST_Mud_01_NMO.edds"', MudMaskMap='"{816ABEBED1A52FF3}Assets/_SharedData/DetailMask/ST_Mud_01_Mask.edds"', MudUVTransform=uv("mud", round(0.8 * size, 2)))
    return out


def sheets(names, paint, suffix="", grain="KAT1Extras_Paint_NMO"):
    """two materials for every sheet: painted parts, whose camouflage lies in the first UV set, and parts of plain colour. With a suffix only the first one, in another paint"""
    for s in names:
        MATERIAL["Paint_" + s + suffix] = emat("Paint_" + s + suffix, "MatPBRMulti", **surface(s, "paint", (paint, grain), 0.05, 0.12, 1.3, (2, "steel", "0.16 0.155 0.145", 4, 1.2, 0.4, 0.5), True))
        if suffix:
            continue
        MATERIAL["Parts_" + s] = emat("Parts_" + s, "MatPBRMulti", **surface(s, "parts", (f"KAT1Extras_{s}_BCR", f"KAT1Extras_{s}_Metal_NMO"), 0.2, 0.25, 1.1, (4, "rubber", "0.045 0.045 0.045", 2 * MAN["sheets"][s], 1.2, 0, 0.25), False))


MATERIAL["Wreck_Burnt"] = emat("Wreck_Burnt", BCRMap=tex("KAT1Extras_Wreck_BCR"), NMOMap=tex("KAT1Extras_Paint_NMO"))
sheets(["HEP", "CRN"], "KAT1Extras_Paint_Green_BCR")
sheets(["TIP", "TIPBed"], kat1("Assets/Vehicles/Wheeled/KAT1/Data/KAT1_Paint_Flecktarn_BCR.edds"), grain=kat1("Assets/Vehicles/Wheeled/KAT1/Data/KAT1_Paint_NMO.edds"))      # camouflage of the KAT1, as on the cab
for _file in ("KAT1_7t_Body", *(f"Lights/KAT1_7t_Light_{n}" for n in ("Rear_L", "Indicator_RL", "Convoy"))):      # the cab and the lamps keep the materials they have there
    for _name, _target in re.findall(r'SourceMaterial "([^"]+)"\s+AssignedMaterial ("[^"]+")', (KAT1 / f"Assets/Vehicles/Wheeled/KAT1/{_file}.xob.meta").read_text(encoding="utf-8")):
        MATERIAL.setdefault(_name, _target)


def change(path, kind, text, original):
    """a file of the game or of the Bundeswehr Mod with something added: same path and ID as the original"""
    write(path, text)
    meta(path, kind, original=original)


# ---------------------------------------------------------------- decontamination truck: the 7 t of the KAT1 mod as it is, with the equipment HEP 70 in place of the benches
HEP_LOAD = prefab("HEP_Load", "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I("hepmesh")} {{
   Object {ref(model("HEP_Load"))}
  }}
  Hierarchy {I("hephierarchy")} {{
  }}
  RigidBody {I("hepbody")} {{
   ModelGeometry 1
   Static 0
  }}
  Andx_CorePartComponent {I("heppart")} {{
   m_sWreckModel {ref(model("HEP_Load_Wreck"))}
  }}
 }}
}}''')


def truck(name, title, parent, mass, cost, slots, more=""):
    """a version of a KAT1: parent is a prefab of the KAT1 mod, the IDs of the components are those of its base"""
    return prefab(name, "", f'''Vehicle : {kat1("Prefabs/Vehicles/Wheeled/KAT1/" + parent + ".et")} {{
 ID "@ID@"
 components {{
  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{
   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{
    Name "{title}"
    m_Image {ref(f"{PREVIEWS}/{name}.edds")}
    m_EntityBudgetCost {{
     SCR_EntityBudgetValue "{{5EDC86E4AF8908B6}}" {{
      m_Value {cost}
     }}
    }}
   }}
  }}
  RigidBody "{{51DAA09FECF52BBF}}" {{
   Mass {mass}
  }}
  SlotManagerComponent "{{55BCE45E438E4CFF}}" {{
   Slots {{
{indent(slots, 4)}
   }}
  }}{nl + indent(more, 2) if more else ''}
 }}
}}''')


DECON = truck("KAT1_7t_decon", "KAT1 7 t (decontamination)", "KAT1_7t_canvas", 16780, 260, f'''RegisteringComponentSlotInfo Cargo {{
 Prefab ""
}}
EntitySlotInfo Load {{
 PivotID "v_root"
 MergePhysics 1
 DisablePhysicsInteraction 1
 Prefab {ref(HEP_LOAD)}
}}''')      # mass: gross weight from its data, tanks full

# ---------------------------------------------------------------- crane truck: the 10 t of the KAT1 mod with the loading crane, folded. Its bones carry the joints, no controls yet: axes and limits stand in the manifest under "crane"
CRN_LOAD = prefab("CRN_Load", "VehParts", f'''GenericEntity {{
 ID "@ID@"
 components {{
  MeshObject {I("crnmesh")} {{
   Object {ref(model("CRN_Load"))}
  }}
  Hierarchy {I("crnhierarchy")} {{
  }}
  RigidBody {I("crnbody")} {{
   ModelGeometry 1
   Static 0
  }}
  Andx_CorePartComponent {I("crnpart")} {{
   m_sWreckModel {ref(model("CRN_Load_Wreck"))}
  }}
 }}
}}''')
IN_THE_WAY = ("05", "07")      # stacks of supplies of the 10 t where column and boom are
CRANE = truck("KAT1_10t_crane", "KAT1 10 t (loading crane)", "KAT1_10t", 15400, 320, f'''EntitySlotInfo Load {{
 PivotID "v_root"
 MergePhysics 1
 DisablePhysicsInteraction 1
 Prefab {ref(CRN_LOAD)}
}}
{nl.join(f'EntitySlotInfo SupplyStorage_{n} {{{nl} Prefab ""{nl}}}' for n in IN_THE_WAY)}
EntitySlotInfo SupplyStorage_09 {{
 Offset -0.55 1.58 -5.57
}}''')      # mass: empty weight from the data; the boom ends above the last row, so its left stack stands further back

# ---------------------------------------------------------------- tipper: cab, drive and seats of the KAT1, body of its own
TIP = MAN["tipper"]
TIP_BODY = model("TIP_Body")
SECS = 1.2      # side boards, as those of the KAT1
# signal of the script: bone, movement, axis, range, seconds. The boards hang straight down while the bed tips, the rear board swings out by its own weight
MOVES = {"Tip_Rear": ("v_tip_rear", "Rotation", 0, TIP["rear"], 0), "Tip_Left": ("v_tip_left", "Rotation", 2, -TIP["side"], 0), "Tip_Right": ("v_bed", "Rotation", 2, TIP["side"], 0),
         "Gate": ("v_gate", "Rotation", 0, -TIP["rear"], 0, "Tip_Rear"), "Hang_L": ("v_side_hang_l", "Rotation", 2, TIP["side"], 0, "Tip_Left"), "Hang_R": ("v_side_hang_r", "Rotation", 2, -TIP["side"], 0, "Tip_Right"),
         "Side_L": ("v_side_l", "Rotation", 2, -180, SECS), "Side_R": ("v_side_r", "Rotation", 2, 180, SECS),
         "CylTurn_Rear": ("v_cyl_rear", "Rotation", 0, TIP["rear"], 0), "CylTurn_Left": ("v_cyl_left", "Rotation", 2, -TIP["side"], 0), "CylTurn_Right": ("v_cyl", "Rotation", 2, TIP["side"], 0),
         **{f"CylStroke_{i}": (f"v_cyl_{i}", "Translate", 1, round(TIP["lift"] * i / 3, 3), 0, "CylStroke") for i in (1, 2, 3)}}
PROCS = nl.join(proc("tip" + n, ref(animation(n, *v[:5], TIP_BODY, *v[5:])), [v[0]]) for n, v in MOVES.items())
SHARE = lambda way, i, full: " ".join(f"{round(s[i] / full, 4) + 0:g}" for s in TIP["way"][way])
KAT1_BASE = (KAT1 / "Prefabs/Vehicles/Wheeled/KAT1/KAT1_7t_Base.et").read_text(encoding="utf-8")


def tip_lamps():
    """rear lamps: glowing copies of their own, light 1.03 m further forward than on the 7 t"""
    glow, light = [], []
    for n in ("Rear_L", "Rear_R", "Indicator_RL", "Indicator_RR", "Convoy"):
        part = prefab("TIP_ES_" + n, "Lights", f'''GameEntity : "{{A50B7F75B249F351}}Prefabs/Vehicles/Core/Lights/VehicleEmissiveSurface_Base.et" {{
 ID "@ID@"
 components {{
  MeshObject "{{54DEF48745980A1F}}" {{
   Object {ref(model("TIP_Light_" + n, "Lights"))}
  }}
 }}
}}''')
        glow.append(f"SCR_EmissiveLightSurfaceSlot Light_{n} {{\n Prefab {ref(part)}\n}}")
    for slot, info, x, y, z in re.findall(r'SCR_LightSlot ("\{\w+\}") : "[^"]+" \{\s+(?:LightType \w+\s+)?LightPositionInfo EntitySlotInfo ("\{\w+\}") \{\s+Offset (\S+) (\S+) (\S+)', KAT1_BASE):
        if float(z) < -4:
            light.append(f"SCR_LightSlot {slot} {{\n LightPositionInfo EntitySlotInfo {info} {{\n  Offset {x} {y} {round(float(z) + 1.03, 3):g}\n }}\n}}")
    if len(light) != 7:
        sys.exit(f"tipper: {len(light)} lights at the rear, expected 7")
    return f"LightSlots {{\n{indent(nl.join(light), 1)}\n}}\nEmissiveSurfaceSlots {{\n{indent(nl.join(glow), 1)}\n}}"


def moved(name, info, offset, radius=None):
    """a place of the KAT1's actions, somewhere else"""
    key = re.search(r'UserActionContext ("\{\w+\}") \{\s+ContextName "' + name + '"', KAT1_BASE)[1]
    return f"UserActionContext {key} {{\n Position PointInfo {info} {{\n  Offset {offset}\n }}\n" + (f" Radius {radius}\n" if radius else "") + "}"


def info(name):
    return re.search(r'ContextName "' + name + r'"\s+Position PointInfo ("\{\w+\}")', KAT1_BASE)[1]


def tip_action(key, more, where, cls="Andx_KAT1ExtrasTipAction"):
    return f'''{cls} {I("tipaction" + key)} {{
 ParentContextList {{
  "{where}"
 }}
{indent(more, 1)}
}}'''


SEAT = f'''{seat_actions(CARGO_IDS, ["door_r01", "passenger_m_idle"], ["door_r01_int"], ["passenger_m_idle"])}
PassengerPositionInfo EntitySlotInfo {I("seatm")} {{
 PivotID "passenger_m_idle"
}}
SeatType 4
DoorInfoList {{
 1
}}
UIInfo SCR_ActionUIInfo {I("seatmui")} {{
 Name "Passenger, middle"
}}
BaseCoverage 0.3
ContextName "passenger_m_idle"
m_DefaultOccupantData SCR_DefaultOccupantData {I("seatmcrew")} {{
 m_sDefaultOccupantPrefab "{{F75723B07DC7667B}}Prefabs/Characters/Factions/BLUFOR/Bundeswehr/BWAR_Character_Crewman.et"
}}'''
_x, _y, _z = TIP["switch"]      # the model's y is the game's z
_wx, _wy, _wz = TIP["winch_rear"]
TIPPER = truck("KAT1_7t_tipper", "KAT1 7 t (tipper)", "KAT1_7t_Base", 11900, 220, '''RegisteringComponentSlotInfo Cargo {
 Prefab ""
}''', f'''MeshObject "{{51DAA09FEFBFC0E7}}" {{
 Object {ref(TIP_BODY)}
}}
SCR_BaseCompartmentManagerComponent "{{20FB66C5DCB8DF72}}" {{
 CompartmentSlots {{
  CargoCompartmentSlot Passenger_m01 : "{{9BD4548866DA1807}}Prefabs/Vehicles/Core/Configs/CargoCompartment_Base.conf" {{
{indent(SEAT, 3)}
  }}
 }}
}}
BaseLightManagerComponent "{{51E210F17D2534F7}}" {{
{indent(tip_lamps(), 1)}
}}
SCR_WheeledDamageManagerComponent "{{141326E9FD94FE40}}" {{
 "Additional hit zones" {{
  SCR_FlammableHitZone Hull {{
   m_pDestructionHandler SCR_DestructionBaseHandler "{{DA2EA523AA0702FE}}" {{
    m_sWreckModel {ref(model("TIP_Wreck"))}
   }}
  }}
 }}
}}
CarProcAnimComponent "{{A201E6A6F82F2CDA}}" {{
 Parameters {{
{indent(PROCS, 2)}
 }}
}}
Andx_CoreWinchComponent "{{82D4533ED121894B}}" {{
 m_vRearEnd {_wx} {_wz} {_wy}
}}
Andx_CoreHitchComponent "{{92D7D9FE02162CC1}}" {{
 m_vPosition 0 1.08 -3.93
}}
Andx_KAT1ExtrasTipperComponent {I("tipper")} {{
 m_aTurnRear {{
  {SHARE("rear", 0, TIP["rear"])}
 }}
 m_aStrokeRear {{
  {SHARE("rear", 1, TIP["lift"])}
 }}
 m_aTurnSide {{
  {SHARE("side", 0, TIP["side"])}
 }}
 m_aStrokeSide {{
  {SHARE("side", 1, TIP["lift"])}
 }}
}}
ActionsManagerComponent "{{C97BE5489221AE18}}" {{
 ActionContexts {{
{indent(nl.join([moved("winch_rear", info("winch_rear"), f"{_wx} {round(_wz - 1, 3)} {round(_wy, 3)}"), moved("plate_rear", info("plate_rear"), f"{TIP['plate'][0]} {round(TIP['plate'][2] - 1, 3)} {round(TIP['plate'][1] - .015, 3)}"),
                 context("tip_switch", "v_body", f"{_x} {round(_z - 1, 3)} {round(_y - .05, 3)}", 0.1), context("tip_side_l", "v_side_l", "0 0.25 0.5", 0.8), context("tip_side_r", "v_side_r", "0 0.25 0.5", 0.8)]), 2)}
 }}
 additionalActions {{
  Andx_KAT1SignalAction "{{01BD7E126E73813B}}" {{
   ParentContextList {{
    "none"
   }}
  }}
{indent(nl.join([*(tip_action(k, f"m_eSwitch {k}", "tip_switch") for k in ("REAR", "LEFT", "RIGHT", "LOWER", "STOP")),
                 *(tip_action("side" + s, f'm_sSignalName "KAT1Extras_Side_{s}"{nl}m_sTextOn "Open side board"{nl}m_sTextOff "Close side board"', "tip_side_" + s.lower(), "Andx_KAT1ExtrasBoardAction") for s in "LR")]), 2)}
 }}
}}''')      # the tailgate action of the 7 t goes to a place that does not exist. Mass: empty weight from the data
VEHICLES = [DECON, TIPPER, CRANE]

# ---------------------------------------------------------------- lists of the game: Game Master and vehicle depots
REG = "Configs/Editor/PlaceableEntities/KAT1Extras_Vehicles.conf"
write(REG, f'''SCR_PlaceableEntitiesRegistry {{
 m_sAddon "Andx_KAT1Extras"
 m_sSourceDirectory "{{F9291FCE0C1F7605}}Prefabs/Vehicles"
 m_bExposed 1
 m_Prefabs {{
  {" ".join(ref(v) for v in VEHICLES)}
 }}
}}''')
meta(REG, "CONFResourceClass")
change("Prefabs/Editor/Modes/EditorModeEdit.et", "EntityTemplateResourceClass", f'''SCR_EditorModeEntity : "{{E56F54E533ACE527}}Prefabs/Editor/Modes/EditorModeBase.et" {{
 ID "54F0A77282A3AA3B"
 components {{
  SCR_PlacingEditorComponent "{{5145484399BAA2E7}}" {{
   m_Registries {{
    SCR_PlaceableEntitiesRegistry {I("gamemaster")} : {ref(REG)} {{
    }}
   }}
  }}
 }}
}}''', "59EF8ECAE1DCD417")
change("Configs/EntityCatalog/BWAR/BWAR_Vehicles_EntityCatalog.conf", "CONFResourceClass", "SCR_EntityCatalog {\n m_aEntityEntryList {\n" + nl.join(f'''  SCR_EntityCatalogEntry {I("depot" + v)} {{
   m_sEntityPrefab {ref(v)}
   m_aEntityDataList {{
    SCR_EntityCatalogSpawnerData {I("depotslot" + v)} {{
     m_eSlotTypes VEHICLE_MEDIUM
    }}
    SCR_EntityCatalogAmbientVehicleData {I("ambient" + v)} {{
     m_fSpawnWeight 0
    }}
   }}
  }}''' for v in VEHICLES) + "\n }\n}", "4C76B16758D08561")
# ---------------------------------------------------------------- saved games: one line more in the game's list for cars
change("Configs/Systems/Persistence/Configuration/Vehicle/Car.conf", "CONFResourceClass", f'''EntityPersistenceConfig : "{{C676762C801B4B31}}Configs/Systems/Persistence/Configuration/Vehicle/Vehicle.conf" {{
 ComponentSerializers {{
  Andx_KAT1ExtrasTipperComponentSerializer {I("savetipper")} {{
  }}
 }}
}}''', "1F9D595A322F3843")
print("done", *VEHICLES)
