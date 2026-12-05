"""Read KiCad symbol and footprint libraries (stock and project-local). Shared by the check and generator scripts."""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexpr import Q, child, children, name, parse  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
STOCK_SYM = "/usr/share/kicad/symbols"
STOCK_FP = "/usr/share/kicad/footprints"
PROJECT_SYM = os.path.join(ROOT, "hardware/libs/macropad.kicad_sym")
PROJECT_FP = os.path.join(ROOT, "hardware/libs/macropad.pretty")

_libs = {}


def load_lib(lib):
    if lib not in _libs:
        path = PROJECT_SYM if lib == "macropad" else os.path.join(STOCK_SYM, lib + ".kicad_sym")
        with open(path) as f:
            tree = parse(f.read())
        _libs[lib] = {s[1]: s for s in children(tree, "symbol")}
    return _libs[lib]


def flat_symbol(lib, nm):
    """The symbol with `extends` resolved, as a fresh deep copy named `nm`."""
    node = load_lib(lib)[nm]
    ext = child(node, "extends")
    if not ext:
        return copy.deepcopy(node)
    parent = flat_symbol(lib, ext[1])
    pname = str(ext[1])
    out = parent
    out[1] = Q(nm)
    for c in children(node, "property"):
        for i, pc in enumerate(out):
            if isinstance(pc, list) and name(pc) == "property" and pc[1] == c[1]:
                out[i] = copy.deepcopy(c)
                break
        else:
            out.append(copy.deepcopy(c))
    for sub in children(out, "symbol"):
        if sub[1].startswith(pname + "_"):
            sub[1] = Q(nm + sub[1][len(pname):])
    return out


def embed_symbol(lib, nm):
    """Flattened symbol named 'lib:nm' as KiCad stores it in a schematic's lib_symbols."""
    s = flat_symbol(lib, nm)
    s[1] = Q(f"{lib}:{nm}")
    return s


def symbol_pins(lib, nm):
    """List of dicts: number, name, type, x, y, angle, length (library coordinates, y up)."""
    out = []
    for sub in children(flat_symbol(lib, nm), "symbol"):
        for p in children(sub, "pin"):
            at = child(p, "at")
            out.append(dict(number=str(child(p, "number")[1]), name=str(child(p, "name")[1]), type=p[1],
                            x=float(at[1]), y=float(at[2]), angle=int(float(at[3])),
                            length=float(child(p, "length")[1])))
    return out


def symbol_prop(lib, nm, key):
    for c in children(flat_symbol(lib, nm), "property"):
        if c[1] == key:
            return str(c[2])
    return None


def footprint_path(fp_id):
    lib, nm = fp_id.split(":")
    if lib == "macropad":
        return os.path.join(PROJECT_FP, nm + ".kicad_mod")
    return os.path.join(STOCK_FP, lib + ".pretty", nm + ".kicad_mod")


def load_footprint(fp_id):
    with open(footprint_path(fp_id)) as f:
        return parse(f.read())


def footprint_pads(fp):
    """List of dicts for each pad: name, kind (smd/thru_hole/np_thru_hole), shape, x, y, w, h, drill (w, h or None)."""
    out = []
    for p in children(fp, "pad"):
        at = child(p, "at")
        size = child(p, "size")
        dr = child(p, "drill")
        drill = None
        if dr:
            vals = [v for v in dr[1:] if v != "oval"]
            drill = (float(vals[0]), float(vals[1]) if len(vals) > 1 else float(vals[0]))
        out.append(dict(name=str(p[1]), kind=str(p[2]), shape=str(p[3]), x=float(at[1]), y=float(at[2]),
                        w=float(size[1]), h=float(size[2]), drill=drill,
                        layers=[str(x) for x in (child(p, "layers") or [])[1:]]))
    return out
