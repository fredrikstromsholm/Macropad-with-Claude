#!/usr/bin/env python3
"""Post-layout checks on the saved PCB (read only). Run it after you save the layout in KiCad.

Reads hardware/macropad.kicad_pcb (or --pcb FILE) and checks the placement decisions recorded in
docs/spec.md and docs/footprints.md. Expect FAIL lines until the layout is done: the footprints are
imported on F.Cu and not yet placed.

  1. Sides: keys' sockets SW1..SW9 and LED1..LED9 on B.Cu; encoder SW10 and XIAO U1 on F.Cu.
  2. Socket holes: each socket's two plated holes land on the MX contact positions relative to its key
     center, (-3.81, -2.54) and (2.54, -5.08) in KiCad's y-down frame (docs/footprints.md, Cherry MX). This also
     catches the wrong flip direction (the footprint expects a left-right flip), which puts the holes
     mirrored north to south.
  3. LED to key: every LED sits at x = 0, y = +4.7 from the center of exactly one key (Adafruit NeoKey
     Breakout, docs/footprints.md), tolerance 0.3 mm, and every key has exactly one LED.
  4. LED chirality: pads 1 -> 4 turn clockwise on screen, as in the Adafruit board seen from the front.
     A pad pattern that is mirrored (for example a LED left on F.Cu) fails.
  5. Firmware: the key under LEDn equals rgb_matrix.layout[n-1].matrix in firmware/macropad/keyboard.json,
     so the chain order on the board is what the firmware drives.

Absolute pad position = footprint position + RotatePoint(stored pad offset, footprint rotation). This was
checked against positions KiCad's own DRC report for rotated footprints (2026-12-06).
Exit code 0 = all PASS, 1 = at least one FAIL.
"""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_pinmap import read_pinmap  # noqa: E402
from sexpr import child, children, parse, prop  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOL = 0.01          # mm, socket holes
LED_TOL = 0.3       # mm, LED position against the key
LED_DY = 4.7        # mm, y-down, from the key center (Adafruit NeoKey Breakout 4.699)
MX_CONTACTS = {(-3.81, -2.54), (2.54, -5.08)}   # docs/footprints.md, Cherry MX
KEYS = [f"SW{i}" for i in range(1, 10)]
LEDS = [f"LED{i}" for i in range(1, 10)]

results = []


def check(what, ok, detail=""):
    results.append((ok, what, detail))


def rotate_point(x, y, deg):
    """KiCad RotatePoint (y down): positive angle turns counterclockwise on screen."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return x * c + y * s, y * c - x * s


class Fp:
    def __init__(self, node):
        self.node = node
        self.ref = str(prop(node, "Reference"))
        self.layer = str(child(node, "layer")[1])
        at = child(node, "at")
        self.x, self.y = float(at[1]), float(at[2])
        self.rot = float(at[3]) if len(at) > 3 else 0.0

    def pads(self, name, kind=None):
        """Absolute centers of the pads with this name (and type, e.g. thru_hole, if given)."""
        out = []
        for p in children(self.node, "pad"):
            if str(p[1]) == name and (kind is None or str(p[2]) == kind):
                at = child(p, "at")
                dx, dy = rotate_point(float(at[1]), float(at[2]), self.rot)
                out.append((self.x + dx, self.y + dy))
        return out


def fmt(pt):
    return f"({pt[0]:.3f}, {pt[1]:.3f})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pcb", default=os.path.join(ROOT, "hardware/macropad.kicad_pcb"))
    ap.add_argument("--firmware", default=os.path.join(ROOT, "firmware/macropad/keyboard.json"))
    a = ap.parse_args()

    fps = {}
    for node in children(parse(open(a.pcb).read()), "footprint"):
        f = Fp(node)
        fps[f.ref] = f
    missing = [r for r in KEYS + LEDS + ["SW10", "U1"] if r not in fps]
    if missing:
        print(f"FAIL  footprints missing from the PCB: {missing}")
        return 1

    # 1. sides
    bad = [r for r in KEYS + LEDS if fps[r].layer != "B.Cu"]
    check("sockets SW1..SW9 and LED1..LED9 are on B.Cu", not bad, f"not on B.Cu: {bad}")
    bad = [r for r in ("SW10", "U1") if fps[r].layer != "F.Cu"]
    check("encoder SW10 and XIAO U1 are on F.Cu", not bad, f"not on F.Cu: {bad}")

    # 2. socket holes against the MX contacts
    bad = []
    for r in KEYS:
        f = fps[r]
        holes = {(round(x - f.x, 3), round(y - f.y, 3)) for x, y in f.pads("1", "thru_hole") + f.pads("2", "thru_hole")}
        ok = len(holes) == 2 and all(any(abs(h[0] - m[0]) <= TOL and abs(h[1] - m[1]) <= TOL for m in MX_CONTACTS)
                                     for h in holes)
        if not ok:
            bad.append(f"{r} holes at {sorted(holes)}")
    check("socket holes sit on the MX contact positions (-3.81,-2.54) and (2.54,-5.08) from the key center",
          not bad, "; ".join(bad[:3]) + (f"; and {len(bad) - 3} more" if len(bad) > 3 else "")
          + ("  (wrong flip direction or rotation?)" if bad else ""))

    # 3. LED to key
    owner = {}
    bad = []
    for r in LEDS:
        l = fps[r]
        near = min(KEYS, key=lambda k: math.hypot(fps[k].x - l.x, fps[k].y - l.y))
        dx, dy = l.x - fps[near].x, l.y - fps[near].y
        owner[r] = near
        if abs(dx) > LED_TOL or abs(dy - LED_DY) > LED_TOL:
            bad.append(f"{r} is ({dx:.2f}, {dy:.2f}) from {near}")
    check(f"each LED sits at x = 0, y = +{LED_DY} from its nearest key center (tolerance {LED_TOL})", not bad,
          "; ".join(bad[:3]) + (f"; and {len(bad) - 3} more" if len(bad) > 3 else ""))
    dup = sorted({k for k in owner.values() if list(owner.values()).count(k) > 1})
    check("every key has exactly one LED", len(set(owner.values())) == 9, f"keys with two LEDs: {dup}")

    # 4. LED chirality
    bad = []
    for r in LEDS:
        l = fps[r]
        (p1,), (p4,) = l.pads("1"), l.pads("4")
        v1, v4 = (p1[0] - l.x, p1[1] - l.y), (p4[0] - l.x, p4[1] - l.y)
        if v1[0] * v4[1] - v1[1] * v4[0] <= 0:
            bad.append(r)
    check("LED pads 1 -> 4 turn clockwise on screen (not mirrored)", not bad, f"mirrored: {bad}")

    # 5. firmware order
    _, pos = read_pinmap()
    matrix_of = {sw: rc for rc, sw in pos.items()}
    if not os.path.exists(a.firmware):
        print("SKIP  firmware file does not exist")
    else:
        layout = json.load(open(a.firmware))["rgb_matrix"]["layout"]
        bad = []
        for n, r in enumerate(LEDS):
            want = tuple(layout[n]["matrix"])
            got = matrix_of.get(owner[r])
            if got != want:
                bad.append(f"{r} is under {owner[r]} {got}, firmware has {list(want)}")
        check("firmware rgb_matrix order = the key under each LED, LED1..LED9",
              not bad, "; ".join(bad[:3]) + (f"; and {len(bad) - 3} more" if len(bad) > 3 else ""))

    fails = 0
    for ok, what, detail in results:
        print(("PASS" if ok else "FAIL") + "  " + what + ("" if ok or not detail else f"   ({detail})"))
        fails += not ok
    print(f"\n{len(results) - fails} passed, {fails} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
