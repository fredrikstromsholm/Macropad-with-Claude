#!/usr/bin/env python3
"""Build the project-local symbol and footprint library in hardware/libs/.

Writes (all derived from sources named in hardware/libs/README.md):
  hardware/sym-lib-table, hardware/fp-lib-table
  hardware/libs/macropad.kicad_sym           XIAO_RP2040, SK6812MINI-E
  hardware/libs/macropad.pretty/*.kicad_mod  XIAO, LED (reverse mount), Kailh socket, EC11E

Footprints are derived from third-party files by *filtering/patching* them (see each builder),
not retyped, so the geometry stays as published. Run scripts/check_footprints.py afterwards.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexpr import Q, child, children, dump, name, parse, prop, set_prop, strip_uuids  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REF = os.path.join(ROOT, "docs/datasheets/reference")
LIBS = os.path.join(ROOT, "hardware/libs")
PRETTY = os.path.join(LIBS, "macropad.pretty")
STOCK_FP = "/usr/share/kicad/footprints"


def fx(size=1.27, hide=False, justify=None, thickness=None):
    f = ["font", ["size", size, size]]
    if thickness:
        f.append(["thickness", thickness])
    e = ["effects", f]
    if justify:
        e.append(["justify", *justify.split()])
    if hide:
        e.append(["hide", "yes"])
    return e


# ----------------------------------------------------------------------------- symbols
def pin(etype, x, y, ang, nm, number, length=2.54):
    return ["pin", etype, "line", ["at", x, y, ang], ["length", length],
            ["name", Q(nm), fx()], ["number", Q(number), fx()]]


def symbol(nm, ref, footprint, datasheet, desc, body, pins, keywords="", ref_at=None, val_at=None):
    ext = max(body[1], max(p[3][2] for p in pins), max(-p[3][2] for p in pins))
    props = [
        ["property", Q("Reference"), Q(ref), ["at", *(ref_at or (0, ext + 2.54)), 0],
         fx(justify="left" if ref_at else None)],
        ["property", Q("Value"), Q(nm), ["at", *(val_at or (0, -ext - 2.54)), 0],
         fx(justify="left" if val_at else None)],
        ["property", Q("Footprint"), Q(footprint), ["at", 0, 0, 0], fx(hide=True)],
        ["property", Q("Datasheet"), Q(datasheet), ["at", 0, 0, 0], fx(hide=True)],
        ["property", Q("Description"), Q(desc), ["at", 0, 0, 0], fx(hide=True)],
        ["property", Q("ki_keywords"), Q(keywords), ["at", 0, 0, 0], fx(hide=True)],
    ]
    x0, y0, x1, y1 = body[2:]
    rect = ["rectangle", ["start", x0, y0], ["end", x1, y1],
            ["stroke", ["width", 0.254], ["type", "default"]], ["fill", ["type", "background"]]]
    return ["symbol", Q(nm), ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"], *props,
            ["symbol", Q(nm + "_0_1"), rect],
            ["symbol", Q(nm + "_1_1"), *pins]]


def build_symbols():
    # XIAO RP2040. Pad numbers follow the Seeed footprint (pad 1 at the USB-C end), and the
    # pin names were checked against the front-view image in docs/datasheets/xiao-rp2040-pinout-sheet.xlsx:
    #   left column top->bottom  = pads 1..7  = D0..D6
    #   right column top->bottom = pads 14..8 = 5V, GND, 3V3, D10, D9, D8, D7
    left = [("D0", "1"), ("D1", "2"), ("D2", "3"), ("D3", "4"), ("D4", "5"), ("D5", "6"), ("D6", "7")]
    right = [("5V", "14"), ("GND", "13"), ("3V3", "12"), ("D10", "11"), ("D9", "10"), ("D8", "9"), ("D7", "8")]
    pins = []
    for i, (n, num) in enumerate(left):
        pins.append(pin("bidirectional", -12.7, 15.24 - 5.08 * i, 0, n, num))
    for i, (n, num) in enumerate(right):
        et = {"5V": "power_out", "3V3": "power_out", "GND": "power_in"}.get(n, "bidirectional")
        pins.append(pin(et, 12.7, 15.24 - 5.08 * i, 180, n, num))
    xiao = symbol(
        "XIAO_RP2040", "U", "macropad:XIAO_RP2040_DIP_THT",
        "docs/datasheets/xiao-rp2040-pinout-sheet.xlsx",
        "Seeed Studio XIAO RP2040 module, 14 pins. Drawn like the front view (USB-C at the top). "
        "D-pin to GPIO: D0=GPIO26 D1=GPIO27 D2=GPIO28 D3=GPIO29 D4=GPIO6 D5=GPIO7 D6=GPIO0 D7=GPIO1 "
        "D8=GPIO2 D9=GPIO4 D10=GPIO3. Pin numbers follow the Seeed OPL footprint (CC BY-SA 4.0).",
        (0, 19.05, -10.16, 19.05, 10.16, -19.05), pins, "xiao rp2040 seeed")

    # SK6812MINI-E: datasheet section 5 pinout (NOT the plain SK6812MINI's).
    led = symbol(
        "SK6812MINI-E", "LED", "macropad:LED_SK6812MINI-E_ReverseMount",
        "docs/datasheets/sk6812mini-e-rev04-akizuki.pdf",
        "SK6812MINI-E addressable RGB LED, 3.2x2.8 mm. Pins per datasheet section 5: "
        "1 VDD, 2 DOUT, 3 GND, 4 DIN. Not the same as KiCad's LED:SK6812MINI.",
        (0, 5.08, -7.62, 5.08, 7.62, -5.08),
        [pin("power_in", 0, 7.62, 270, "VDD", "1"),
         pin("output", 10.16, 0, 180, "DOUT", "2"),
         pin("power_in", 0, -7.62, 90, "GND", "3"),
         pin("input", -10.16, 0, 0, "DIN", "4")],
        "sk6812 ws2812 rgb led addressable", ref_at=(1.905, 6.35), val_at=(1.905, -6.35))
    lib = ["kicad_symbol_lib", ["version", 20241209], ["generator", Q("build_library.py")],
           ["generator_version", Q("9.0")], xiao, led]
    with open(os.path.join(LIBS, "macropad.kicad_sym"), "w") as f:
        f.write(dump(lib) + "\n")


# ----------------------------------------------------------------------------- footprints
def read_fp(path):
    with open(path) as f:
        return parse(f.read())


def write_fp(fp):
    nm = fp[1]
    with open(os.path.join(PRETTY, nm + ".kicad_mod"), "w") as f:
        f.write(dump(fp) + "\n")


def set_descr(fp, text):
    set_prop(fp, "Description", text)


def drop(fp, pred):
    return fp[:2] + [c for c in fp[2:] if not pred(c)]


def build_xiao():
    fp = strip_uuids(read_fp(os.path.join(REF, "XIAO-RP2040-DIP.kicad_mod")))
    fp[1] = Q("XIAO_RP2040_DIP_THT")
    # Header sockets only: drop Seeed's SMD (castellation) pads and the unresolvable 3D model refs.
    fp = drop(fp, lambda c: name(c) == "pad" and c[2] == "smd")
    fp = drop(fp, lambda c: name(c) == "model")
    for c in children(fp, "attr"):
        c[1] = "through_hole"
    set_prop(fp, "Value", "XIAO_RP2040")
    # Seeed's reference/value text is 0.635 mm, below the project's 0.8 mm DRC minimum.
    # Use KiCad's default 1.0 mm with 0.15 mm stroke.
    for p in children(fp, "property"):
        if p[1] in ("Reference", "Value"):
            font = child(child(p, "effects"), "font")
            child(font, "size")[1:] = [1.0, 1.0]
            child(font, "thickness")[1] = 0.15
    set_prop(fp, "Datasheet", "docs/datasheets/xiao-rp2040-pinout-sheet.xlsx")
    set_descr(fp, "Seeed XIAO RP2040 on 2x7 header sockets, through-hole pads only. Derived from "
                  "Seeed-Studio/OPL_Kicad_Library XIAO-RP2040-DIP.kicad_mod (CC BY-SA 4.0, share-alike applies): "
                  "SMD pads and 3D model references removed. Pad 1 = D0 at the USB-C end (+x).")
    write_fp(fp)


def build_kailh():
    fp = strip_uuids(read_fp(os.path.join(REF, "SW_MX_HS_CPG151101S11_1u.kicad_mod")))
    fp[1] = Q("SW_MX_HotSwap_Kailh_CPG151101S11_1u")
    fp = drop(fp, lambda c: name(c) == "model")
    set_prop(fp, "Value", "CPG151101S11")
    set_prop(fp, "Datasheet", "docs/datasheets/kailh-cpg151101s11-1-spec.pdf")
    set_descr(fp, "Kailh CPG151101S11 MX hot-swap socket. PLACE ON B.Cu (flip it): the pads are mirrored "
                  "relative to the MX contact pins. Derived from marbastlib (ebastler) "
                  "SW_MX_HS_CPG151101S11_1u.kicad_mod, CERN-OHL-P-2.0, geometry checked against the Kailh spec; "
                  "3D model reference removed.")
    # Tidy the reference text so it does not sit on the pads.
    write_fp(fp)


def build_encoder():
    src = os.path.join(STOCK_FP, "Rotary_Encoder.pretty",
                       "RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm.kicad_mod")
    fp = strip_uuids(read_fp(src))
    fp[1] = Q("RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm_Tabs11.0")
    moved = 0
    for p in children(fp, "pad"):
        if p[1] == "MP":
            at = child(p, "at")
            # stock slots are at y=-3.1 and 8.1 (11.2 apart); Drawing No. 3 wants 11.0 between centers
            at[2] = "-3.0" if float(at[2]) < 0 else "8.0"
            moved += 1
    assert moved == 2
    fp = drop(fp, lambda c: name(c) == "model")
    # old-format footprint: fix descr/value text
    for c in children(fp, "descr"):
        c[1] = Q("Alps EC11E15244B2 encoder with push switch, vertical shaft. Derived from KiCad stock "
                 "RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm (CC-BY-SA 4.0 with KiCad library exception); "
                 "mounting slot centers moved from 11.2 to 11.0 mm apart per alps-ec11e-catalog.pdf page 2, "
                 "Drawing No. 3. 3D model reference removed.")
    for t in children(fp, "fp_text"):
        if t[1] == "value":
            t[2] = Q(fp[1])
    write_fp(fp)


def build_led():
    """SK6812MINI-E reverse mount. Pads are in the 'bottom view' frame (viewed from outside the board
    on the side the part is mounted), so place it on B.Cu: pin 1 at upper right (datasheet p.4 BOTTOM VIEW).
    Pad geometry: community footprint (kicad-footprints MR !3331) pulled back 0.3 mm so copper stays 0.3 mm
    from the cut-out (decided 2026-12-05)."""
    lay = lambda *a: ["layers", *[Q(x) for x in a]]
    stroke = lambda w, t="solid": ["stroke", ["width", w], ["type", t]]
    pads = []
    for num, (x, y) in {"1": (2.75, -0.75), "2": (2.75, 0.75), "3": (-2.75, 0.75), "4": (-2.75, -0.75)}.items():
        pads.append(["pad", Q(num), "smd", "rect", ["at", x, y], ["size", 1.3, 0.82],
                     lay("F.Cu", "F.Mask", "F.Paste")])
    r, hx, hy = 0.2, 1.8, 1.6
    d = 0.2 * 0.70710678
    cut = []
    segs = [((-hx + r, -hy), (hx - r, -hy)), ((hx, -hy + r), (hx, hy - r)),
            ((hx - r, hy), (-hx + r, hy)), ((-hx, hy - r), (-hx, -hy + r))]
    for (a, b) in segs:
        cut.append(["fp_line", ["start", *map(lambda v: round(v, 4), a)], ["end", *map(lambda v: round(v, 4), b)],
                    stroke(0.05), ["layer", Q("Edge.Cuts")]])
    arcs = [((hx - r, -hy), (hx - r + d, -hy + r - d), (hx, -hy + r)),
            ((hx, hy - r), (hx - r + d, hy - r + d), (hx - r, hy)),
            ((-hx + r, hy), (-hx + r - d, hy - r + d), (-hx, hy - r)),
            ((-hx, -hy + r), (-hx + r - d, -hy + r - d), (-hx + r, -hy))]
    for s, m, e in arcs:
        cut.append(["fp_arc", ["start", *[round(v, 4) for v in s]], ["mid", *[round(v, 4) for v in m]],
                    ["end", *[round(v, 4) for v in e]], stroke(0.05), ["layer", Q("Edge.Cuts")]])
    body = [(-1.6, -1.4), (1.6, -1.4), (1.6, 1.4), (-1.2, 1.4), (-1.6, 1.0)]   # chamfer at the GND (pin 3) corner
    fab = [["fp_line", ["start", *body[i]], ["end", *body[(i + 1) % 5]], stroke(0.1), ["layer", Q("F.Fab")]]
           for i in range(5)]
    fp = ["footprint", Q("LED_SK6812MINI-E_ReverseMount"), ["version", 20241229],
          ["generator", Q("build_library.py")], ["generator_version", Q("9.0")], ["layer", Q("F.Cu")],
          ["property", Q("Reference"), Q("REF**"), ["at", 0, -2.6, 0], ["layer", Q("F.SilkS")],
           fx(1, thickness=0.15)],
          ["property", Q("Value"), Q("SK6812MINI-E"), ["at", 0, 2.6, 0], ["layer", Q("F.Fab")],
           fx(1, thickness=0.15)],
          ["property", Q("Datasheet"), Q("docs/datasheets/sk6812mini-e-rev04-akizuki.pdf"), ["at", 0, 0, 0],
           ["layer", Q("F.Fab")], ["hide", "yes"], fx(1.27)],
          ["property", Q("Description"),
           Q("SK6812MINI-E RGB LED, reverse mount: PLACE ON B.Cu with the body through the 3.6x3.2 r0.2 cut-out "
             "(Edge.Cuts in this footprint). Pads drawn in the datasheet BOTTOM VIEW frame, pin 1 = VDD upper right. "
             "Pads 1.3x0.82 at x=+/-2.75, pitch 1.5, datasheet p.4 sec 4-6 (pads pulled back 0.3 from the "
             "cut-out versus the community footprint, KiCad MR 3331). Which face emits light is UNVERIFIED."),
           ["at", 0, 0, 0], ["layer", Q("F.Fab")], ["hide", "yes"], fx(1.27)],
          ["attr", "smd"],
          *fab, *cut, *pads,
          ["fp_circle", ["center", 3.65, -1.5], ["end", 3.8, -1.5], stroke(0.1), ["fill", "yes"],
           ["layer", Q("F.SilkS")]],
          ["fp_rect", ["start", -3.8, -1.8], ["end", 3.8, 1.8], stroke(0.05), ["fill", "no"], ["layer", Q("F.CrtYd")]],
          ["fp_text", "user", Q("${REFERENCE}"), ["at", 0, 0, 0], ["layer", Q("F.Fab")],
           ["effects", ["font", ["size", 0.6, 0.6], ["thickness", 0.09]]]],
          ["embedded_fonts", "no"]]
    write_fp(fp)


def write_tables():
    hw = os.path.join(ROOT, "hardware")
    # The project lists the stock symbol libraries it uses so ERC and the netlist work without a global
    # sym-lib-table (this machine has none). ${KICAD9_SYMBOL_DIR} is KiCad's own variable.
    stock = ["Device", "Diode", "Switch", "power", "74xGxx"]
    rows = ['\t(lib (name "macropad")(type "KiCad")(uri "${KIPRJMOD}/libs/macropad.kicad_sym")(options "")'
            '(descr "Project-local symbols (XIAO RP2040, SK6812MINI-E)"))']
    rows += [f'\t(lib (name "{lb}")(type "KiCad")(uri "${{KICAD9_SYMBOL_DIR}}/{lb}.kicad_sym")(options "")'
             f'(descr "KiCad stock library"))' for lb in stock]
    with open(os.path.join(hw, "sym-lib-table"), "w") as f:
        f.write("(sym_lib_table\n\t(version 7)\n" + "\n".join(rows) + "\n)\n")
    with open(os.path.join(hw, "fp-lib-table"), "w") as f:
        f.write('(fp_lib_table\n\t(version 7)\n\t(lib (name "macropad")(type "KiCad")'
                '(uri "${KIPRJMOD}/libs/macropad.pretty")(options "")'
                '(descr "Project-local footprints"))\n)\n')


def canonicalize():
    """Round-trip through kicad-cli so the files are in KiCad's own format (also proves they load)."""
    import shutil
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["kicad-cli", "fp", "upgrade", "--force", "-o", tmp + "/macropad.pretty", PRETTY],
                       check=True, capture_output=True)
        subprocess.run(["kicad-cli", "sym", "upgrade", "--force", "-o", tmp + "/macropad.kicad_sym",
                        os.path.join(LIBS, "macropad.kicad_sym")], check=True, capture_output=True)
        for fn in os.listdir(tmp + "/macropad.pretty"):
            shutil.copy(os.path.join(tmp, "macropad.pretty", fn), os.path.join(PRETTY, fn))
        shutil.copy(tmp + "/macropad.kicad_sym", os.path.join(LIBS, "macropad.kicad_sym"))


if __name__ == "__main__":
    os.makedirs(PRETTY, exist_ok=True)
    write_tables()
    build_symbols()
    build_xiao()
    build_kailh()
    build_encoder()
    build_led()
    canonicalize()
    print("library written to", LIBS)
