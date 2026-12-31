"""Write materials, import settings and prefabs of the rare KAT1 versions.

Usage: python tools/build_addon.py      after export, bake and make_surfaces.py in model/, whose manifest it reads
Every ID is derived from the file path, so a rerun never changes one. Values marked "estimate" have no source yet, see model/PLAN.md.
Files of the KAT1 mod are only referred to: their IDs are read from the meta files in ../kat1_dev.
"""
import re
import sys

from enf import A, CORE, I, MAN, MATERIAL, emat, guid, indent, meta, model, nl, prefab, ref, REPO, ROOT, write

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


def tex(name):
    return ref(f"{A}/Data/{name}.edds")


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


def sheets(names, paint, suffix=""):
    """two materials for every sheet: painted parts, whose camouflage lies in the first UV set, and parts of plain colour. With a suffix only the first one, in another paint"""
    for s in names:
        MATERIAL["Paint_" + s + suffix] = emat("Paint_" + s + suffix, "MatPBRMulti", **surface(s, "paint", (f"KAT1Extras_Paint_{paint}_BCR", "KAT1Extras_Paint_NMO"), 0.05, 0.12, 1.3, (2, "steel", "0.16 0.155 0.145", 4, 1.2, 0.4, 0.5), True))
        if suffix:
            continue
        MATERIAL["Parts_" + s] = emat("Parts_" + s, "MatPBRMulti", **surface(s, "parts", (f"KAT1Extras_{s}_BCR", f"KAT1Extras_{s}_Metal_NMO"), 0.2, 0.25, 1.1, (4, "rubber", "0.045 0.045 0.045", 2 * MAN["sheets"][s], 1.2, 0, 0.25), False))


MATERIAL["Wreck_Burnt"] = emat("Wreck_Burnt", BCRMap=tex("KAT1Extras_Wreck_BCR"), NMOMap=tex("KAT1Extras_Paint_NMO"))
sheets(["HEP"], "Green")


def kat1(path):
    """reference to a file of the KAT1 mod"""
    return re.search(r'Name ("\{[0-9A-F]{16}\}[^"]+")', (KAT1 / (path + ".meta")).read_text(encoding="utf-8"))[1]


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


def truck(name, title, parent, mass, cost, slots):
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
  }}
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
VEHICLES = [DECON]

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
print("done", *VEHICLES)
