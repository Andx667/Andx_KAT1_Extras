"""Take the pictures of the running game: previews for the Game Master, pictures for guide and Workshop page.
Before: Workbench with this addon, no other one, a World Editor window as wide as possible, world worlds/GameMaster/GM_Arland.ent, tool play.
Run: python model/game_pictures.py [previews] [decon] [tipper] [crane] [workshop]      without names: all. After previews: tools/build_addon.py and import .edds"""
import math
import re
import sys
import time
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import workbench as wb

FOLDER = "Prefabs/Vehicles/Wheeled/KAT1_Extras/"
X, Z, YAW = 2960, 1640, 200
DOCS = wb.ROOT.parent / "docs/images"


def t(cmd, arg="", wait=0.0):
    r = wb.tool(cmd, arg, 60)
    time.sleep(wait)
    return r


def spawn(prefab, x, z):
    for _ in range(30):      # right after "tool play" the world is still loading
        r = t("spawn", f"{prefab} {x:.3f} {z:.3f} {YAW} keep", 0.5)
        if "spawned" in r:
            return
        time.sleep(1)
    sys.exit(f"{prefab}: {r}")


def grab(name):
    file = wb.PROFILE / "profile" / f"ex_{name}.png"
    file.unlink(missing_ok=True)
    t("shot", file.stem)
    size, end = -1, time.time() + 30
    while time.time() < end:
        time.sleep(0.5)
        now = file.stat().st_size if file.exists() else -1
        if now > 0 and now == size:
            break
        size = now
    return Image.open(file).convert("RGB")


def cut(a, w, h):
    k = min(a.width / w, a.height / h)
    x, y = int((a.width - w * k) / 2), int((a.height - h * k) / 2)
    return a.crop((x, y, x + int(w * k), y + int(h * k))).resize((w, h), Image.LANCZOS)


def shot(name, cam, w, h):
    """cam: x y z  tx ty tz  height of the picture in degrees; cut to w x h from the middle, the same in a window of any shape"""
    *place, angle = cam.split()
    a = grab(name)
    part = min(1, a.width * h / (w * a.height))
    angle = math.degrees(2 * math.atan(math.tan(math.radians(float(angle) / 2)) / part))
    for wait in (3, 0.3):      # the first picture still shows coarse models
        t("cam", " ".join(place) + f" {angle:.2f}", wait); a = grab(name)
    return cut(a, w, h)


def save(a, path, w, h):
    path.parent.mkdir(parents=True, exist_ok=True)
    cut(a, w, h).save(path, quality=88, optimize=True, progressive=True)


def guide(name, cam, number=None):
    """Guide 1400 x 875; with a number also for the Workshop page"""
    save(shot(name, cam, 1400, 875), DOCS / f"{name}.jpg", 1400, 875)
    if number:
        save(shot(name, cam, 1920, 1080), SHOP / f"{number}_{name.replace('-', '_')}.jpg", 1920, 1080)


LOOK = "4.6 2.2 5.6 0 .95 .5 32"


def truck(name):
    t("clear", "", 0.5); spawn(f"{FOLDER}{name}.et", X, Z)
    t("time", "14"); t("weather", "Clear"); t("gm", "Trailer", 6); t("rest", "park", 2)


def act(pattern):
    """every action whose name fits and that can be done now"""
    for line in [x for x in t("actions").splitlines() if re.search(pattern, x) and "allowed true" in x]:
        t("act", line.split()[0], 0.4)
    time.sleep(3)


def decon_open():
    truck("KAT1_7t_decon"); t("user", "0.9 0 -6", 1); act("'Take down canvas"); act("'Open side board"); t("user", "-14 0 -25", 4)


def tip(way, seconds=17):
    """a driver sits down, starts the engine and tips the bed; goes away afterwards"""
    truck("KAT1_7t_tipper"); t("user", "-14 0 -25", 1); t("crew", "0", 2); t("drive", "1 0 0 1", 2)
    line = next(x for x in t("actions").splitlines() if f"to the {way}'" in x)
    t("act", line.split()[0], seconds)


def tipper():
    DOCS.mkdir(parents=True, exist_ok=True)
    truck("KAT1_7t_tipper")
    shot("tipper", "9.4 3.2 8.4 0 1.4 -0.2 36", 1600, 1000).save(DOCS / "tipper.jpg", quality=88)
    for way, cam in (("rear", "8.8 2.6 -8.4 0 2.1 -1.2 44"), ("left", "-8.0 2.6 -7.4 0 1.8 -1.2 44"), ("right", "8.0 2.6 -7.4 0 1.8 -1.2 44")):
        tip(way); shot("tipper-" + way, cam, 1600, 1000).save(DOCS / f"tipper-{way}.jpg", quality=88)


def previews():
    folder = wb.ROOT / "UI/Textures/EditorPreviews/KAT1_Extras"; folder.mkdir(parents=True, exist_ok=True)
    truck("KAT1_7t_tipper")
    shot("KAT1_7t_tipper", "8.6 3.6 6.6 0 1.45 -0.1 38", 800, 600).save(folder / "KAT1_7t_tipper.tif", compression="tiff_lzw")
    truck("KAT1_10t_crane")
    shot("KAT1_10t_crane", "-8.6 4.2 7.2 0 1.5 -1.3 44", 800, 600).save(folder / "KAT1_10t_crane.tif", compression="tiff_lzw")
    decon_open()
    shot("KAT1_7t_decon", "8.6 3.6 6.6 0 1.45 -0.55 40", 800, 600).save(folder / "KAT1_7t_decon.tif", compression="tiff_lzw")


def decon():
    DOCS.mkdir(parents=True, exist_ok=True)
    decon_open()
    for n, c in (("decon-right", "6.4 2.9 -5.2 0 1.8 -1.9 48"), ("decon-left", "-6.4 2.9 -5.2 0 1.8 -1.9 48"), ("decon-panel", "-0.9 3.05 1.0 0 2.62 -0.95 40")):
        shot(n, c, 1600, 1000).save(DOCS / f"{n}.jpg", quality=88)
    truck("KAT1_7t_decon")
    shot("decon", "9.4 3.2 8.4 0 1.4 -0.4 38", 1600, 1000).save(DOCS / "decon.jpg", quality=88)


def crane():
    """folded crane: whole truck, from above, close by with the left boards down, outriggers"""
    DOCS.mkdir(parents=True, exist_ok=True)
    truck("KAT1_10t_crane")
    for n, c in (("crane", "-9.6 3.8 8.0 0 1.4 -0.9 33"), ("crane-above", "-4.6 5.4 -7.4 -0.2 1.9 -2.6 40"), ("crane-outrigger", "-4.2 1.0 -3.6 -1.0 1.0 -2.1 36")):
        shot(n, c, 1600, 1000).save(DOCS / f"{n}.jpg", quality=88)
    t("user", "-2.4 0 -2.8", 1); act("'Open side board"); t("user", "-14 0 -25", 3)      # boards open only for somebody beside them
    for n, c in (("crane-near", "-3.6 3.1 -4.4 -0.5 2.35 -2.7 46"),):
        shot(n, c, 1600, 1000).save(DOCS / f"{n}.jpg", quality=88)


def workshop():
    """pictures of the Workshop page, 1920 x 1080"""
    shop = wb.ROOT.parent / "workshop"; k = 0
    def page(name, cam):
        nonlocal k; k += 1; shot(name, cam, 1920, 1080).save(shop / f"{k:02}_{name}.jpg", quality=88)
    tip("rear"); page("tipper_rear", "8.8 2.6 -8.4 0 2.1 -1.2 44"); shot("preview", "8.8 2.6 -8.4 0 2.1 -1.2 44", 1920, 1080).save(shop / "preview.jpg", quality=88)
    tip("left"); page("tipper_left", "-8.0 2.6 -7.4 0 1.8 -1.2 44")
    truck("KAT1_7t_tipper"); page("tipper", "9.4 3.2 8.4 0 1.4 -0.2 36")
    decon_open(); page("decon_left", "-6.4 2.9 -5.2 0 1.8 -1.9 48"); page("decon_right", "6.4 2.9 -5.2 0 1.8 -1.9 48"); page("decon_panel", "-0.9 3.05 1.0 0 2.62 -0.95 40")
    truck("KAT1_7t_decon"); page("decon", "9.4 3.2 8.4 0 1.4 -0.4 38")


def crane_shop():
    """the two pictures of the crane truck for the Workshop, after those of tipper and decontamination truck"""
    shop = wb.ROOT.parent / "workshop"; truck("KAT1_10t_crane")
    for n, c in (("08_crane", "-9.6 3.8 8.0 0 1.4 -0.9 33"), ("09_crane_above", "-4.6 5.4 -7.4 -0.2 1.9 -2.6 44")):
        shot(n, c, 1920, 1080).save(shop / f"{n}.jpg", quality=88)


ALL = (previews, decon, tipper, crane, workshop, crane_shop)
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
