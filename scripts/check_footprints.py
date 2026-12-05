#!/usr/bin/env python3
"""Check the project footprints against the numbers recorded in docs/footprints.md.

Every expected value below is copied from docs/footprints.md (section named in the comment), not
from the footprint files, so a typo in a footprint shows up as FAIL. Also checks that each symbol's
pin numbers exist as pads in the footprint it is assigned to.

Exit code 0 = all PASS, 1 = at least one FAIL.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from klib import (footprint_pads, load_footprint, symbol_pins, symbol_prop)  # noqa: E402
from sexpr import child, children  # noqa: E402

results = []
TOL = 1e-3


def check(part, what, ok, detail=""):
    results.append((ok, part, what, detail))


def near(a, b, tol=TOL):
    return abs(a - b) <= tol


def pad_by_name(pads, nm, kind=None):
    return [p for p in pads if p["name"] == nm and (kind is None or p["kind"] == kind)]


# ---------------------------------------------------------------- EC11E (footprints.md: Alps EC11E15244B2)
def check_encoder():
    part = "EC11E"
    fp = load_footprint("macropad:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm_Tabs11.0")
    pads = footprint_pads(fp)
    one = lambda n: pad_by_name(pads, n)[0]
    A, B, C, S1, S2 = (one(n) for n in ("A", "B", "C", "S1", "S2"))
    check(part, "A/C/B in one row, 2.5 pitch (A to B = 5)",
          near(A["x"], C["x"]) and near(B["x"], C["x"]) and near(abs(C["y"] - A["y"]), 2.5) and near(abs(B["y"] - A["y"]), 5.0),
          f"A={A['x'], A['y']} C={C['x'], C['y']} B={B['x'], B['y']}")
    check(part, "C is between A and B", min(A["y"], B["y"]) < C["y"] < max(A["y"], B["y"]))
    check(part, "switch pins D/E (S1/S2) 5 apart in one row", near(S1["x"], S2["x"]) and near(abs(S1["y"] - S2["y"]), 5.0))
    check(part, "S1/S2 centered over C", near((S1["y"] + S2["y"]) / 2, C["y"]), f"mid={(S1['y'] + S2['y']) / 2} C={C['y']}")
    check(part, "A/C/B row to S1/S2 row = 14.5", near(abs(S1["x"] - C["x"]), 14.5), f"{abs(S1['x'] - C['x'])}")
    mps = pad_by_name(pads, "MP")
    check(part, "two mounting tabs (MP)", len(mps) == 2)
    if len(mps) == 2:
        check(part, "tab slot centers 11.0 apart (Drawing No. 3: 12.5 outer-to-outer, 1.5 wide)",
              near(abs(mps[0]["y"] - mps[1]["y"]), 11.0), f"{abs(mps[0]['y'] - mps[1]['y'])}")
        check(part, "tabs on the centerline between the pin rows",
              all(near(m["x"], 7.5) for m in mps) and near((mps[0]["y"] + mps[1]["y"]) / 2, C["y"]),
              f"x={[m['x'] for m in mps]} mid={(mps[0]['y'] + mps[1]['y']) / 2}")
        check(part, "tabs 7.5 from the A/C/B row", all(near(abs(m["x"] - C["x"]), 7.5) for m in mps))
        for m in mps:
            d = m["drill"]
            check(part, f"slot drill >= 1.5 wide x 2.6 long (+0.1/0) at y={m['y']}",
                  d is not None and d[1] >= 1.5 - TOL and d[0] >= 2.6 - TOL and d[1] <= 1.7 and d[0] <= 3.0, f"drill={d}")
    for n in ("A", "B", "C", "S1", "S2"):
        d = one(n)["drill"]
        check(part, f"pin {n} hole diameter 1.0 (+0.1/0)", d is not None and 1.0 - TOL <= d[0] <= 1.1 + TOL, f"drill={d}")


# ---------------------------------------------------------------- Kailh socket (footprints.md: Kailh CPG151101S11-1)
def check_kailh():
    part = "Kailh"
    fp = load_footprint("macropad:SW_MX_HotSwap_Kailh_CPG151101S11_1u")
    pads = footprint_pads(fp)
    holes = {p["name"]: p for p in pads if p["kind"] == "thru_hole"}
    check(part, "two plated holes (pads 1 and 2)", set(holes) == {"1", "2"})
    h1, h2 = holes["1"], holes["2"]
    check(part, "hole diameter 3.00", near(h1["drill"][0], 3.0) and near(h2["drill"][0], 3.0))
    check(part, "holes 6.35 apart horizontally", near(abs(h1["x"] - h2["x"]), 6.35), f"{abs(h1['x'] - h2['x'])}")
    check(part, "holes 2.54 apart vertically", near(abs(h1["y"] - h2["y"]), 2.54), f"{abs(h1['y'] - h2['y'])}")
    for n, h in holes.items():
        big = [p for p in pads if p["name"] == n and p["kind"] == "smd" and near(p["w"], 2.55) and near(p["h"], 2.5)]
        check(part, f"pad {n}: one 2.55 x 2.5 solder pad", len(big) == 1)
        if big:
            dx = big[0]["x"] - h["x"]
            other = h2 if n == "1" else h1
            outward = 1 if h["x"] > other["x"] else -1
            check(part, f"pad {n}: pad centered 3.55 outward from its hole, same y (marbastlib)",
                  near(dx * outward, 3.55) and near(big[0]["y"], h["y"]), f"dx={dx} dy={big[0]['y'] - h['y']}")
    # Mirrored versus the MX contacts => must go on the bottom layer. The stock Cherry footprint has its origin
    # at pad 1 (not the key center), so convert to key-center coordinates using its 4 mm center hole. The two
    # contacts of a switch are interchangeable, so compare positions as a set, not by pad number.
    mxpads = footprint_pads(load_footprint("Button_Switch_Keyboard:SW_Cherry_MX_1.00u_PCB"))
    cen = [p for p in mxpads if p["kind"] == "np_thru_hole" and near(p["drill"][0], 4.0)][0]
    mx = {(round(p["x"] - cen["x"], 3), round(p["y"] - cen["y"], 3)) for p in mxpads if p["name"] in ("1", "2")}
    check(part, "MX contacts (-3.81,-2.54) and (2.54,-5.08) relative to the key center (stock Cherry footprint)",
          mx == {(-3.81, -2.54), (2.54, -5.08)}, f"{sorted(mx)}")
    mirrored = {(round(-h["x"], 3), round(h["y"], 3)) for h in (h1, h2)}
    check(part, "socket holes are the x-mirror of the MX contacts (so: place on B.Cu)", mirrored == mx,
          f"mirrored sockets={sorted(mirrored)} MX={sorted(mx)}")
    npth = sorted((p["x"], p["drill"][0]) for p in pads if p["kind"] == "np_thru_hole")
    check(part, "NPTH: center 3.9878 and two pegs 1.75 at +/-5.08 (Cherry 4.0 / 1.7 rounded)",
          len(npth) == 3 and near(npth[0][0], -5.08) and near(npth[2][0], 5.08) and near(npth[0][1], 1.75)
          and near(npth[1][0], 0) and near(npth[1][1], 3.9878), f"{npth}")


# ---------------------------------------------------------------- SK6812MINI-E (footprints.md: SK6812MINI-E)
def arc_radius(s, m, e):
    (ax, ay), (bx, by), (cx, cy) = s, m, e
    a = math.dist(s, m)
    b = math.dist(m, e)
    c = math.dist(s, e)
    area = abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay)) / 2
    return a * b * c / (4 * area)


def check_led():
    part = "SK6812MINI-E"
    fp = load_footprint("macropad:LED_SK6812MINI-E_ReverseMount")
    pads = footprint_pads(fp)
    by = {p["name"]: p for p in pads}
    check(part, "4 SMD pads named 1..4", sorted(by) == ["1", "2", "3", "4"] and all(p["kind"] == "smd" for p in pads))
    # BOTTOM VIEW frame (datasheet p.4): 4 upper-left, 1 upper-right, 3 lower-left, 2 lower-right (upper = -y)
    want = {"1": (1, -1), "2": (1, 1), "3": (-1, 1), "4": (-1, -1)}
    check(part, "pin numbering = datasheet BOTTOM VIEW (1 UR, 2 LR, 3 LL, 4 UL)",
          all((by[n]["x"] > 0) == (sx > 0) and (by[n]["y"] > 0) == (sy > 0) for n, (sx, sy) in want.items()),
          str({n: (by[n]["x"], by[n]["y"]) for n in by}))
    check(part, "pad width (y) 0.82", all(near(p["h"], 0.82) for p in pads))
    check(part, "gap between upper and lower pad 0.68 (pitch 1.5)",
          near(abs(by["1"]["y"] - by["2"]["y"]) - 0.82, 0.68) and near(abs(by["3"]["y"] - by["4"]["y"]) - 0.82, 0.68),
          f"{abs(by['1']['y'] - by['2']['y']) - 0.82}")
    # Edge.Cuts cut-out
    pts, radii = [], []
    for ln in children(fp, "fp_line"):
        if str(child(ln, "layer")[1]) == "Edge.Cuts":
            for k in ("start", "end"):
                pts.append((float(child(ln, k)[1]), float(child(ln, k)[2])))
    for ar in children(fp, "fp_arc"):
        if str(child(ar, "layer")[1]) == "Edge.Cuts":
            ps = [(float(child(ar, k)[1]), float(child(ar, k)[2])) for k in ("start", "mid", "end")]
            pts += ps
            radii.append(arc_radius(*ps))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    check(part, "cut-out 3.6 x 3.2 (community footprint, MR 3331)", near(w, 3.6) and near(h, 3.2), f"{w} x {h}")
    check(part, "cut-out corner radius 0.2 on 4 corners", len(radii) == 4 and all(near(r, 0.2, 0.005) for r in radii), f"{radii}")
    check(part, "cut-out clears the 3.2 x 2.8 body", w >= 3.2 and h >= 2.8)
    cx = max(xs)
    clearances = [abs(p["x"]) - p["w"] / 2 - cx for p in pads]
    # copper starts at |x| - w/2; cut-out edge at cx
    check(part, "copper to cut-out edge >= 0.3 (design choice, fab minimum UNVERIFIED)",
          all(c >= 0.3 - TOL for c in clearances), f"{[round(c, 3) for c in clearances]}")
    # lead: from the body edge (1.6) outward by 1.34, 0.68 wide
    lead_x0, lead_x1 = 1.6, 1.6 + 1.34
    ov = [min(abs(p["x"]) + p["w"] / 2, lead_x1) - max(abs(p["x"]) - p["w"] / 2, lead_x0) for p in pads]
    check(part, "each pad overlaps the lead by >= 0.8 mm (lead 1.34 long x 0.68 wide)", all(o >= 0.8 for o in ov) and
          all(p["h"] >= 0.68 for p in pads), f"{[round(o, 3) for o in ov]}")
    check(part, "pad copper only on F.Cu (flip to B.Cu when placed)", all("F.Cu" in p["layers"] for p in pads))


# ---------------------------------------------------------------- XIAO (footprints.md: Seeed XIAO RP2040)
# Pad -> name from the front-view image in docs/datasheets/xiao-rp2040-pinout-sheet.xlsx, left column top to
# bottom = D0..D6, right column top to bottom = 5V, GND, 3V3, D10, D9, D8, D7, mapped to Seeed pad numbers
# (pad 1 at the USB-C end).
XIAO_PADS = {"1": "D0", "2": "D1", "3": "D2", "4": "D3", "5": "D4", "6": "D5", "7": "D6",
             "8": "D7", "9": "D8", "10": "D9", "11": "D10", "12": "3V3", "13": "GND", "14": "5V"}


def check_xiao():
    part = "XIAO"
    fp = load_footprint("macropad:XIAO_RP2040_DIP_THT")
    pads = footprint_pads(fp)
    check(part, "14 through-hole pads, no SMD", len(pads) == 14 and all(p["kind"] == "thru_hole" for p in pads))
    ok = True
    for i in range(1, 15):
        p = pad_by_name(pads, str(i))
        if len(p) != 1:
            ok = False
            continue
        p = p[0]
        ex = 7.62 - 2.54 * (i - 1) if i <= 7 else -7.62 + 2.54 * (i - 8)
        ey = -7.62 if i <= 7 else 7.62
        ok &= near(p["x"], ex) and near(p["y"], ey)
    check(part, "pad 1..7 at y=-7.62, x=+7.62..-7.62; pad 8..14 at y=+7.62, x=-7.62..+7.62 (2.54 pitch, rows 15.24)", ok)
    check(part, "pads 1.524 round, drill 0.889", all(near(p["w"], 1.524) and near(p["drill"][0], 0.889) for p in pads))
    pins = {p["number"]: p["name"] for p in symbol_pins("macropad", "XIAO_RP2040")}
    check(part, "symbol pin number -> name matches the pinout-sheet table", pins == XIAO_PADS,
          "" if pins == XIAO_PADS else f"{pins}")


# ---------------------------------------------------------------- symbol pins vs assigned footprint pads
ASSIGNMENTS = [
    ("macropad", "XIAO_RP2040", "macropad:XIAO_RP2040_DIP_THT"),
    ("macropad", "SK6812MINI-E", "macropad:LED_SK6812MINI-E_ReverseMount"),
    ("Switch", "SW_Push", "macropad:SW_MX_HotSwap_Kailh_CPG151101S11_1u"),
    ("Device", "RotaryEncoder_Switch", "macropad:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm_Tabs11.0"),
    ("Diode", "1N4148W", "Diode_SMD:D_SOD-123"),
    ("74xGxx", "74AHCT1G125", "Package_TO_SOT_SMD:SOT-23-5"),
    ("Device", "C_Small", "Capacitor_SMD:C_0805_2012Metric"),
    ("Device", "R_Small", "Resistor_SMD:R_0805_2012Metric"),
]


def check_symbol_footprint_pairs():
    for lib, sym, fp_id in ASSIGNMENTS:
        pins = {p["number"] for p in symbol_pins(lib, sym)}
        padnames = {p["name"] for p in footprint_pads(load_footprint(fp_id))}
        missing = pins - padnames
        check(f"{lib}:{sym}", f"every symbol pin has a pad in {fp_id}", not missing,
              f"missing pads {sorted(missing)}" if missing else f"pins {sorted(pins)}")
    # facts read from datasheets, see spec.md decisions
    p = {x["number"]: x["name"] for x in symbol_pins("macropad", "SK6812MINI-E")}
    check("SK6812MINI-E", "symbol pins 1 VDD, 2 DOUT, 3 GND, 4 DIN (datasheet section 5)",
          p == {"1": "VDD", "2": "DOUT", "3": "GND", "4": "DIN"}, str(p))
    p = {x["number"]: x["name"] for x in symbol_pins("Diode", "1N4148W")}
    check("1N4148W", "symbol K=1, A=2 (cathode = pad 1 = silkscreen band side, KiCad convention)",
          p == {"1": "K", "2": "A"}, str(p))
    p = {x["number"]: (x["name"], x["type"]) for x in symbol_pins("74xGxx", "74AHCT1G125")}
    check("74AHCT1G125", "pin 3 GND and pin 5 VCC are power pins (TI DBV: 1 OE, 2 A, 3 GND, 4 Y, 5 VCC)",
          p["3"] == ("GND", "power_in") and p["5"] == ("VCC", "power_in"), str(p))
    check("74AHCT1G125", "pin 1 is an input and pin 4 the output side (OE input, Y tri-state output)",
          p["1"][1] == "input" and p["2"][1] == "input" and p["4"][1] == "tri_state", str(p))


if __name__ == "__main__":
    check_encoder()
    check_kailh()
    check_led()
    check_xiao()
    check_symbol_footprint_pairs()
    fails = 0
    for ok, part, what, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  [{part}] {what}" + (f"   ({detail})" if (detail and not ok) else ""))
        fails += not ok
    print(f"\n{len(results) - fails} passed, {fails} failed")
    sys.exit(1 if fails else 0)
