#!/usr/bin/env python3
"""Generate hardware/macropad.kicad_sch from docs/pinmap.md and docs/spec.md decisions.

Net names, XIAO pins and the matrix follow docs/pinmap.md (single source of truth); the LED chain
passives follow the "LED chain" section of docs/spec.md. Connections are made with net labels placed
exactly on pin end points (plus a few short wires), so the file stays readable in KiCad.

Safety (CLAUDE.md rule 3): refuses to overwrite a schematic that already contains symbols unless --force.
Close KiCad before running, then reopen the project. Run scripts/erc.sh afterwards.
"""
import argparse
import math
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from klib import ROOT, embed_symbol, flat_symbol, symbol_pins  # noqa: E402
from sexpr import Q, child, children, dump  # noqa: E402

SCH = os.path.join(ROOT, "hardware/macropad.kicad_sch")
ROOT_UUID = "9e016b84-eb14-4980-98d5-2712c13822cb"   # from the empty project's schematic
PROJECT = "macropad"
_ns = uuid.UUID(ROOT_UUID)
_count = [0]


def uid():
    _count[0] += 1
    return Q(str(uuid.uuid5(_ns, str(_count[0]))))


def n(v):
    v = round(float(v), 4)
    return str(int(v)) if v == int(v) else str(v)


def rotate(x, y, deg):
    """Rotate (x, y) counterclockwise by deg in a y-up frame."""
    c, s = round(math.cos(math.radians(deg)), 10), round(math.sin(math.radians(deg)), 10)
    return x * c - y * s, x * s + y * c


FONT = ["effects", ["font", ["size", 1.27, 1.27]]]


class Placed:
    def __init__(self, lib, sym, ref, x, y, rot):
        self.lib, self.sym, self.ref, self.x, self.y, self.rot = lib, sym, ref, x, y, rot
        self.pins = {p["number"]: p for p in symbol_pins(lib, sym)}

    def pin(self, number):
        """(x, y, outward_angle) of a pin end in sheet coordinates."""
        p = self.pins[str(number)]
        rx, ry = rotate(p["x"], p["y"], self.rot)
        return round(self.x + rx, 4), round(self.y - ry, 4), (p["angle"] + 180 + self.rot) % 360


class Sheet:
    def __init__(self):
        self.items, self.used, self.pwr, self.flg = [], {}, 0, 0
        self.refs = {}

    # --- symbols
    def place(self, lib, sym, ref, value, footprint, x, y, rot=0, field_at=None):
        self.used[(lib, sym)] = True
        flat = flat_symbol(lib, sym)
        libprops = {c[1]: c for c in children(flat, "property")}
        is_power = lib == "power"
        props = []
        for key in ("Reference", "Value", "Footprint", "Datasheet", "Description"):
            lp = libprops.get(key)
            at = child(lp, "at") if lp else None
            ax, ay = (float(at[1]), float(at[2])) if at else (0.0, 0.0)
            rx, ry = rotate(ax, ay, rot)
            text = {"Reference": ref, "Value": value, "Footprint": footprint or (lp[2] if lp else ""),
                    "Datasheet": lp[2] if lp else "", "Description": lp[2] if lp else ""}[key]
            eff = child(lp, "effects") if lp else None
            eff = [c for c in eff] if eff else ["effects", ["font", ["size", 1.27, 1.27]]]
            if key in ("Footprint", "Datasheet", "Description") and not any(
                    isinstance(c, list) and c[0] == "hide" for c in eff):
                eff = eff + [["hide", "yes"]]
            if field_at and key in field_at:      # explicit sheet position (left-justified) to avoid overlaps
                rx, ry = field_at[key][0] - x, y - field_at[key][1]
                eff = [c for c in eff if not (isinstance(c, list) and c[0] == "justify")] + [["justify", "left"]]
            props.append(["property", Q(key), Q(text), ["at", n(x + rx), n(y - ry), 0], eff])
        p = Placed(lib, sym, ref, x, y, rot)
        node = ["symbol", ["lib_id", Q(f"{lib}:{sym}")], ["at", n(x), n(y), n(rot)], ["unit", 1],
                ["exclude_from_sim", "no"], ["in_bom", "no" if is_power else "yes"],
                ["on_board", "no" if is_power else "yes"], ["dnp", "no"], ["uuid", uid()], *props,
                *[["pin", Q(num), ["uuid", uid()]] for num in p.pins],
                ["instances", ["project", Q(PROJECT), ["path", Q("/" + ROOT_UUID), ["reference", Q(ref)], ["unit", 1]]]]]
        self.items.append(node)
        self.refs[ref] = (lib, sym, value, footprint)
        return p

    def power(self, sym, value, x, y):
        self.pwr += 1
        return self.place("power", sym, f"#PWR{self.pwr:02d}", value, "", x, y)

    def flag(self, x, y):
        self.flg += 1
        return self.place("power", "PWR_FLAG", f"#FLG{self.flg:02d}", "PWR_FLAG", "", x, y)

    # --- wiring
    def wire(self, a, b):
        self.items.append(["wire", ["pts", ["xy", n(a[0]), n(a[1])], ["xy", n(b[0]), n(b[1])]],
                           ["stroke", ["width", 0], ["type", "default"]], ["uuid", uid()]])

    def label(self, text, x, y, angle):
        just = "right" if angle in (180, 270) else "left"
        self.items.append(["label", Q(text), ["at", n(x), n(y), n(angle)],
                           ["effects", ["font", ["size", 1.27, 1.27]], ["justify", just, "bottom"]], ["uuid", uid()]])

    def label_pin(self, placed, number, text):
        x, y, ang = placed.pin(number)
        self.label(text, x, y, ang)

    def nc(self, placed, number):
        x, y, _ = placed.pin(number)
        self.items.append(["no_connect", ["at", n(x), n(y)], ["uuid", uid()]])

    def text(self, s, x, y, size=1.8):
        self.items.append(["text", Q(s), ["exclude_from_sim", "no"], ["at", n(x), n(y), 0],
                           ["effects", ["font", ["size", size, size]], ["justify", "left", "bottom"]], ["uuid", uid()]])

    def gnd(self, placed, number):
        x, y, _ = placed.pin(number)
        self.power("GND", "GND", x, y)

    def v5(self, placed, number):
        x, y, _ = placed.pin(number)
        self.power("+5V", "5V", x, y)

    def render(self):
        syms = [embed_symbol(lib, sym) for (lib, sym) in sorted(self.used)]
        return ["kicad_sch", ["version", 20250114], ["generator", Q("gen_schematic.py")],
                ["generator_version", Q("9.0")], ["uuid", Q(ROOT_UUID)], ["paper", Q("A3")],
                ["title_block", ["title", Q("Macropad")], ["date", Q("2026-12-05")], ["rev", Q("v1")],
                 ["comment", 1, Q("XIAO RP2040, 3x3 MX hot-swap + encoder, 9x SK6812MINI-E")],
                 ["comment", 2, Q("Generated by scripts/gen_schematic.py from docs/pinmap.md")]],
                ["lib_symbols", *syms], *self.items,
                ["sheet_instances", ["path", Q("/"), ["page", Q("1")]]], ["embedded_fonts", "no"]]


# ---------------------------------------------------------------------------------------------- the design
KEY_FP = "macropad:SW_MX_HotSwap_Kailh_CPG151101S11_1u"
DIODE_FP = "Diode_SMD:D_SOD-123"
ENC_FP = "macropad:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm_Tabs11.0"
LED_FP = "macropad:LED_SK6812MINI-E_ReverseMount"
C_FP = "Capacitor_SMD:C_0805_2012Metric"
R_FP = "Resistor_SMD:R_0805_2012Metric"


def diode_after(sh, ref, x, y_row, row_net, start_pin):
    """Diode D on the right of a switch pin end at start_pin=(x, y): anode to the pin, cathode labelled row_net.
    COL2ROW: column -> switch -> diode anode, diode cathode -> row (pinmap.md)."""
    sx, sy = start_pin
    d = sh.place("Diode", "1N4148W", ref, "1N4148W", DIODE_FP, sx + 2.54 + 3.81, sy, 180)
    ax, ay, _ = d.pin("2")           # anode
    sh.wire((sx, sy), (ax, ay))
    sh.label_pin(d, "1", row_net)    # cathode
    return d


def build():
    sh = Sheet()
    sh.text("Macropad v1  (net names and XIAO pins: docs/pinmap.md; decisions: docs/spec.md)", 20.32, 25.4, 3)

    # --- key matrix: SWn at row-major position, pin 1 -> colX, pin 2 -> diode anode, cathode -> rowY
    sh.text("Key matrix, COL2ROW: column -> switch -> diode anode, diode cathode -> row", 40.64, 53.34)
    k = 0
    for r in range(3):
        for c in range(3):
            k += 1
            X0, Y0 = 50.8 + c * 45.72, 66.04 + r * 25.4
            sw = sh.place("Switch", "SW_Push", f"SW{k}", "MX", KEY_FP, X0, Y0)
            sh.label_pin(sw, "1", f"col{c}")
            x2, y2, _ = sw.pin("2")
            diode_after(sh, f"D{k}", X0, r, f"row{r}", (x2, y2))

    # --- encoder with push button: the 4th matrix column (col3), row0, own diode D10
    EX, EY = 220.98, 88.9
    sh.text("Encoder, push button = col3 / row0", EX - 20.32, EY - 15.24)
    enc = sh.place("Device", "RotaryEncoder_Switch", "SW10", "EC11E15244B2", ENC_FP, EX, EY)
    sh.label_pin(enc, "A", "enc_a")
    sh.label_pin(enc, "B", "enc_b")
    cx, cy, _ = enc.pin("C")
    gx = cx - 12.7
    sh.wire((cx, cy), (gx, cy))
    sh.power("GND", "GND", gx, cy)
    sh.label_pin(enc, "S1", "col3")
    x2, y2, _ = enc.pin("S2")
    diode_after(sh, "D10", EX, 0, "row0", (x2, y2))

    # --- XIAO RP2040: net per pin from pinmap.md
    UX, UY = 330.2, 101.6
    sh.text("XIAO RP2040 (USB-C at the top)", UX - 15.24, UY - 25.4)
    u1 = sh.place("macropad", "XIAO_RP2040", "U1", "XIAO_RP2040", "macropad:XIAO_RP2040_DIP_THT", UX, UY)
    left = {"1": "row0", "2": "row1", "3": "row2", "4": "col0", "5": "led_data", "7": "col1"}   # D0..D6
    right = {"11": "enc_b", "10": "enc_a", "9": "col3", "8": "col2"}                              # D10, D9, D8, D7
    for pin, net in {**left, **right}.items():
        sh.label_pin(u1, pin, net)
    sh.nc(u1, "6")      # D5 spare
    sh.nc(u1, "12")     # 3V3 not used
    sh.v5(u1, "14")
    gx, gy, _ = u1.pin("13")
    sh.wire((gx, gy), (gx + 5.08, gy))
    sh.flag(gx + 5.08, gy)                    # PWR_FLAG: GND is only driven by a power_in pin otherwise
    sh.wire((gx + 5.08, gy), (gx + 12.7, gy))
    sh.power("GND", "GND", gx + 12.7, gy)

    # --- LED level shifter + series resistor (spec.md "LED chain")
    SX, SY = 330.2, 190.5
    sh.text("LED data: 3.3 V -> 5 V level shifter, 470R series resistor", SX - 40.64, SY - 40.64)
    u2 = sh.place("74xGxx", "74AHCT1G125", "U2", "74AHCT1G125", "Package_TO_SOT_SMD:SOT-23-5", SX, SY,
                  field_at={"Reference": (SX + 7.62, SY + 3.81), "Value": (SX + 7.62, SY + 6.35)})
    sh.label_pin(u2, "2", "led_data")
    sh.v5(u2, "5")
    sh.gnd(u2, "3")
    ox, oy, _ = u2.pin("1")                         # ~OE tied to GND (enabled)
    sh.wire((ox, oy), (ox + 7.62, oy))
    sh.power("GND", "GND", ox + 7.62, oy)
    yx, yy, _ = u2.pin("4")
    r1 = sh.place("Device", "R_Small", "R1", "470", R_FP, yx + 25.4, yy, 90)
    sh.label_pin(u2, "4", "led_data_5v")
    r1a = r1.pin("1")
    sh.wire((yx, yy), (r1a[0], r1a[1]))
    sh.label_pin(r1, "2", "led_din1")
    c11 = sh.place("Device", "C_Small", "C11", "100nF", C_FP, SX + 25.4, SY - 20.32)
    sh.v5(c11, "1")
    sh.gnd(c11, "2")

    # --- LED chain: LEDn in chain order, 3 per row (chain order is a layout decision, see spec.md)
    sh.text("RGB LEDs SK6812MINI-E, one data line in series; 100nF at each LED, 10uF bulk near LED1", 20.32, 160.02)
    for i in range(9):
        X = 63.5 + (i % 3) * 60.96
        Y = 187.96 + (i // 3) * 38.1
        led = sh.place("macropad", "SK6812MINI-E", f"LED{i + 1}", "SK6812MINI-E", LED_FP, X, Y)
        sh.label_pin(led, "4", f"led_din{i + 1}")
        if i < 8:
            sh.label_pin(led, "2", f"led_din{i + 2}")
        else:
            sh.nc(led, "2")
        sh.v5(led, "1")
        sh.gnd(led, "3")
        cap = sh.place("Device", "C_Small", f"C{i + 1}", "100nF", C_FP, X + 27.94, Y)
        sh.v5(cap, "1")
        sh.gnd(cap, "2")
    bulk = sh.place("Device", "C_Small", "C10", "10uF", C_FP, 33.02, 187.96)
    sh.v5(bulk, "1")
    sh.gnd(bulk, "2")
    return sh


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="overwrite a schematic that already has symbols")
    ap.add_argument("-o", "--output", default=SCH)
    a = ap.parse_args()
    if os.path.exists(a.output) and not a.force:
        with open(a.output) as f:
            if "(lib_id" in f.read():
                sys.exit(f"{a.output} already contains symbols; refusing to overwrite (use --force, "
                         "and note that hand edits in KiCad will be lost)")
    sheet = build()
    with open(a.output, "w") as f:
        f.write(dump(sheet.render()) + "\n")
    print(f"wrote {a.output}: {len(sheet.refs)} symbols")
