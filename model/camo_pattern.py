"""Paint of the vehicles in metres, a class for every one: SHEET (metres), AREA (place of each view on it), ORIGIN, VIEW (shapes of the camouflage). After the module of the same name in Andx Trailers"""
import importlib.util, os, sys
KAT1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kat1_dev', 'model', 'camo_pattern.py')      # only read


class HEP:
    """decontamination equipment and loading crane: plain green"""
    SHEET = 5.0; AREA = {'P': (.05, .05, 4.9, 4.9)}; ORIGIN = {}; VIEW = {}

    @staticmethod
    def view(c, n): return 'P'


class TIP:
    """tipper: the camouflage of the KAT1, on its own texture, so that cab and bed go together. Box and bed of the tipper lie where the bed of the 5 t lies, for which it was traced"""
    @staticmethod
    def of(c, n, camouflaged):
        """-> function from a point to its place on the KAT1's sheet"""
        spec = importlib.util.spec_from_file_location('kat1_camo', KAT1); K = sys.modules.get('kat1_camo')
        if not K: K = sys.modules['kat1_camo'] = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
        return K.place(K.view(c, n) if camouflaged else 'P', n)


def place_on(S, v, n):
    """-> function from a point to its place on the sheet of S (0..1)"""
    a = S.AREA[v]; clamp = lambda x, m: min(max(x, .01), m - .01)
    if v == 'P':      # one projection at a reduced scale, so that even the longest face fits without a fold; the length of the truck runs along the long side
        ax = max(range(3), key=lambda q: abs(n[q])); i, j = ((2, 1), (0, 2), (0, 1))[ax]
        return lambda p: ((a[0] + clamp(a[2] / 2 + .6 * (p[i] - (1.6 if i == 2 else 0)), a[2])) / S.SHEET, (a[1] + clamp(a[3] / 2 + .6 * (p[j] - (1.6 if j == 2 else 0)), a[3])) / S.SHEET)
    (i, j), o = AXES[v], S.ORIGIN[v]
    return lambda p: ((a[0] + clamp(p[i] - o[0], a[2])) / S.SHEET, (a[1] + clamp(p[j] - o[1], a[3])) / S.SHEET)


OF = {'HEP': HEP, 'CRN': HEP, 'TIP': TIP, 'TIPBed': TIP}
