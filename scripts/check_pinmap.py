#!/usr/bin/env python3
"""Check the schematic netlist against docs/pinmap.md (CLAUDE.md rule 5), and pinmap.md against the Seeed pinout xlsx.

Exports a netlist with kicad-cli, then verifies:
  1. pinmap.md D-pin -> GPIO rows match docs/datasheets/xiao-rp2040-pinout-sheet.xlsx
  2. every signal in pinmap.md lands on the right XIAO pad (D-pin -> pad via the Seeed pad numbering)
  3. matrix topology: SWn pin1 on its column, pin2 -> Dn anode, Dn cathode on its row (COL2ROW), per the position map
  4. encoder pins and its push button diode, LED chain nets, power nets
Net names are compared without KiCad's leading '/' (root-sheet local labels).
Exit code 0 = all PASS.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_footprints import XIAO_PADS  # noqa: E402
from sexpr import child, children, parse  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PINMAP = os.path.join(ROOT, "docs/pinmap.md")
XLSX = os.path.join(ROOT, "docs/datasheets/xiao-rp2040-pinout-sheet.xlsx")
SCH = os.path.join(ROOT, "hardware/macropad.kicad_sch")
PAD_OF = {d: p for p, d in XIAO_PADS.items()}

results = []


def check(what, ok, detail=""):
    results.append((ok, what, detail))


def read_xlsx_dpins():
    """D-pin -> GPIO number from the Seeed sheet (column A = GPIO, column L = D name)."""
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    z = zipfile.ZipFile(XLSX)
    ss = ["".join(t.text or "" for t in si.iter("{%s}t" % ns["m"]))
          for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns)]
    cells = {}
    for c in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter("{%s}c" % ns["m"]):
        v = c.find("m:v", ns)
        if v is not None:
            cells[c.get("r")] = ss[int(v.text)] if c.get("t") == "s" else v.text
    out = {}
    for r in range(3, 40):
        d, g = cells.get(f"L{r}"), cells.get(f"A{r}")
        if d and re.fullmatch(r"D\d+", d) and g is not None:
            out[d] = int(float(g))
    return out


def read_pinmap():
    """signal -> (D-pin, GPIO) and the position map {(row, col): ref} from pinmap.md."""
    sig, pos, section = {}, {}, ""
    for line in open(PINMAP):
        if line.startswith("#"):
            section = line.strip()
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        m = re.fullmatch(r"(\w+)(?: \(.*\))?", cells[0]) if cells else None
        if line.startswith("|") and len(cells) >= 3 and m and re.fullmatch(r"D\d+", cells[1]) \
                and re.fullmatch(r"GPIO\d+", cells[2]):
            sig[m.group(1)] = (cells[1], int(cells[2][4:]))
        elif line.startswith("|") and "Matrix position map" in section and re.fullmatch(r"row\d", cells[0]):
            for c, ref in enumerate(cells[1:]):
                if re.fullmatch(r"SW\d+", ref):
                    pos[(int(cells[0][3]), c)] = ref
    sig.pop("spare", None)
    return sig, pos


def read_netlist():
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "n.net")
        subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr", "-o", out, SCH],
                       check=True, capture_output=True)
        tree = parse(open(out).read())
    nets = {}
    for net in children(child(tree, "nets"), "net"):
        nm = str(child(net, "name")[1]).lstrip("/")
        nets[nm] = {(str(child(n, "ref")[1]), str(child(n, "pin")[1])) for n in children(net, "node")}
    return nets


def main():
    nets = read_netlist()
    by_pin = {pin: nm for nm, nodes in nets.items() for pin in nodes}
    net_of = lambda ref, pin: by_pin.get((ref, pin))

    # 1. pinmap vs Seeed sheet
    sig, pos = read_pinmap()
    xl = read_xlsx_dpins()
    bad = {s: (d, g, xl.get(d)) for s, (d, g) in sig.items() if xl.get(d) != g}
    check("pinmap.md D-pin -> GPIO rows all match the Seeed pinout xlsx (%d signals)" % len(sig), not bad, str(bad))
    check("pinmap.md has 7 matrix + 3 other signals (row0-2, col0-3, enc_a, enc_b, led_data)", len(sig) == 10, str(sorted(sig)))

    # 2. each signal on the right XIAO pad
    for s, (d, _) in sorted(sig.items()):
        got = net_of("U1", PAD_OF[d])
        check(f"U1 {d} (pad {PAD_OF[d]}) is net {s}", got == s, f"got {got}")
    check("U1 D5 (spare) left unconnected", (net_of("U1", PAD_OF["D5"]) or "").startswith("unconnected"),
          str(net_of("U1", PAD_OF["D5"])))
    check("U1 3V3 left unconnected (not used)", (net_of("U1", "12") or "").startswith("unconnected"), str(net_of("U1", "12")))
    check("U1 5V pin on net 5V and GND pin on net GND", net_of("U1", "14") == "5V" and net_of("U1", "13") == "GND",
          f"{net_of('U1', '14')} {net_of('U1', '13')}")

    # 3. matrix topology, COL2ROW
    check("position map has SW1..SW9 + the encoder button", len(pos) == 9, str(pos))
    for (r, c), sw in sorted(pos.items()):
        k = sw[2:]
        anode, cathode = net_of(f"D{k}", "2"), net_of(f"D{k}", "1")
        ok = (net_of(sw, "1") == f"col{c}" and net_of(sw, "2") == anode and cathode == f"row{r}"
              and anode and anode.startswith("Net-"))
        check(f"{sw} (row{r}, col{c}): col{c} -> switch -> D{k} anode, D{k} cathode -> row{r}", ok,
              f"sw1={net_of(sw, '1')} sw2={net_of(sw, '2')} anode={anode} cathode={cathode}")
    # encoder button = col3 / row0 with its own diode D10
    a = net_of("D10", "2")
    check("encoder button: col3 -> SW10 S1/S2 -> D10 anode, D10 cathode -> row0",
          net_of("SW10", "S1") == "col3" and net_of("SW10", "S2") == a and a and a.startswith("Net-")
          and net_of("D10", "1") == "row0", f"S1={net_of('SW10', 'S1')} S2={net_of('SW10', 'S2')} D10={a}/{net_of('D10', '1')}")
    check("encoder A=enc_a, B=enc_b, common C=GND", net_of("SW10", "A") == "enc_a" and net_of("SW10", "B") == "enc_b"
          and net_of("SW10", "C") == "GND")
    check("each diode is the only one on its anode net", all(
        len([n for n in nets[net_of(f"D{k}", '2')] if n[0].startswith("D")]) == 1 for k in range(1, 11)))
    check("each column net has 3 switches (col3: only the encoder SW10); each row net has 3 diodes + U1 (row0: 4 diodes)",
          all({n[0] for n in nets[f"col{c}"] if n[0].startswith("SW")} ==
              ({"SW10"} if c == 3 else {f"SW{3 * r + c + 1}" for r in range(3)}) for c in range(4))
          and all(len([n for n in nets[f"row{r}"] if n[0].startswith("D")]) == (4 if r == 0 else 3) for r in range(3)))

    # 4. LED chain (pinmap.md "LED chain nets")
    check("led_data: U1 D4 and U2 pin 2 (A)", nets.get("led_data") == {("U1", "5"), ("U2", "2")}, str(nets.get("led_data")))
    check("led_data_5v: U2 pin 4 (Y) and R1", nets.get("led_data_5v") == {("U2", "4"), ("R1", "1")}, str(nets.get("led_data_5v")))
    check("led_din1: R1 and LED1 DIN (pin 4)", nets.get("led_din1") == {("R1", "2"), ("LED1", "4")}, str(nets.get("led_din1")))
    ok = all(nets.get(f"led_din{i}") == {(f"LED{i - 1}", "2"), (f"LED{i}", "4")} for i in range(2, 10))
    check("led_din2..9: LED(n-1) DOUT (pin 2) to LED n DIN (pin 4)", ok)
    check("LED9 DOUT unconnected", (net_of("LED9", "2") or "").startswith("unconnected"), str(net_of("LED9", "2")))
    check("U2: ~OE (1) and GND (3) on GND, VCC (5) on 5V",
          net_of("U2", "1") == "GND" and net_of("U2", "3") == "GND" and net_of("U2", "5") == "5V")

    # 5. power
    leds = [f"LED{i}" for i in range(1, 10)]
    caps = [f"C{i}" for i in range(1, 12)]
    check("5V net: all LED VDD (pin 1), all caps pin 1, U1 5V, U2 VCC",
          nets["5V"] == {(l, "1") for l in leds} | {(c, "1") for c in caps} | {("U1", "14"), ("U2", "5")}, str(sorted(nets["5V"])))
    check("GND net: all LED GND (pin 3), all caps pin 2, U1 GND, U2 pins 1 and 3, encoder C",
          nets["GND"] == {(l, "3") for l in leds} | {(c, "2") for c in caps} | {("U1", "13"), ("U2", "1"), ("U2", "3"), ("SW10", "C")},
          str(sorted(nets["GND"])))
    expected_nets = {f"row{i}" for i in range(3)} | {f"col{i}" for i in range(4)} | {"enc_a", "enc_b", "led_data", "led_data_5v",
                                                                                   "5V", "GND"} | {f"led_din{i}" for i in range(1, 10)}
    extra = {n for n in nets if n not in expected_nets and not n.startswith(("Net-", "unconnected"))}
    check("no unexpected named nets", not extra, str(extra))

    # 6. firmware (QMK keyboard.json) vs pinmap.md, skipped while it does not exist
    fw = os.path.join(ROOT, "firmware/macropad/keyboard.json")
    if not os.path.exists(fw):
        print("SKIP  firmware/macropad/keyboard.json does not exist")
    else:
        kb = json.load(open(fw))
        gp = lambda sig_name: f"GP{sig[sig_name][1]}"
        check("QMK diode_direction is COL2ROW", kb.get("diode_direction") == "COL2ROW", str(kb.get("diode_direction")))
        check("QMK matrix_pins.rows = row0..row2 GPIOs", kb["matrix_pins"]["rows"] == [gp(f"row{i}") for i in range(3)],
              str(kb["matrix_pins"]["rows"]))
        check("QMK matrix_pins.cols = col0..col3 GPIOs", kb["matrix_pins"]["cols"] == [gp(f"col{i}") for i in range(4)],
              str(kb["matrix_pins"]["cols"]))
        enc = kb["encoder"]["rotary"][0]
        check("QMK encoder pin_a = enc_a, pin_b = enc_b", (enc["pin_a"], enc["pin_b"]) == (gp("enc_a"), gp("enc_b")), str(enc))
        check("QMK ws2812 pin = led_data", kb["ws2812"]["pin"] == gp("led_data"), str(kb["ws2812"]))
        lay = {tuple(k["matrix"]) for k in kb["layouts"]["LAYOUT"]["layout"]}
        want = set(pos) | {(0, 3)}   # + enc_sw: pinmap.md puts the encoder button at row0, col3
        check("QMK layout matrix positions = position map in pinmap.md", lay == want, f"extra {lay - want} missing {want - lay}")
        check("QMK rgb_matrix has 9 LEDs", len(kb["rgb_matrix"]["layout"]) == 9)

    fails = 0
    for ok, what, detail in results:
        print(("PASS" if ok else "FAIL") + "  " + what + ("" if ok or not detail else f"   ({detail})"))
        fails += not ok
    print(f"\n{len(results) - fails} passed, {fails} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
