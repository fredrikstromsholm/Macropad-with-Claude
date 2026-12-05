---
description: Run all hardware checks (footprints, pin map, ERC, DRC) and summarize
---
Run these in order and report one combined summary. Stop and report if a step cannot run; do not guess.

0. **Preflight.** `kicad-cli version` must print 9.x (CLAUDE.md pins 9.0.9). The first lines of `hardware/macropad.kicad_pcb` and `hardware/macropad.kicad_sch` must say `generator_version "9.0"`. A header saying `10.0` means a newer KiCad (the Flatpak one) saved it and `kicad-cli` 9.0.9 cannot load it: stop and tell me, do not touch the file. Also say if `hardware/*.lck` files or a running KiCad suggest the project is open (CLAUDE.md rule 4).
1. `python3 scripts/check_footprints.py`: library footprints against `docs/footprints.md`.
2. `python3 scripts/check_pinmap.py`: pin map, netlist and QMK `keyboard.json`.
3. `scripts/erc.sh`: schematic.
4. `scripts/drc.sh`: PCB, with schematic parity.
5. `python3 scripts/check_layout.py`: placement of the saved PCB (sockets and LEDs on B.Cu, socket holes on the MX contacts, LED position and pad orientation under each key, LED order against `firmware/macropad/keyboard.json`). Every line fails on the imported, unplaced board, so before layout is done report it as "not laid out yet, N of 7 fail as expected" and do not treat it as a problem. After layout, any FAIL is real: explain it. A failing socket-hole line usually means the footprint was flipped top-to-bottom (see `docs/footprints.md`, flip direction), and a failing firmware-order line means `rgb_matrix.layout` has to be reordered.

Output: one line per step (pass/fail, counts), then details only for failures. For DRC, group by type and say which are expected at the current stage:
- `unconnected_items` is expected until routing is done.
- `invalid_outline` is expected until the board outline is drawn.
- Silkscreen warnings (`silk_overlap`, `silk_over_copper`, `silk_edge_clearance`) are expected until placement is finished.
- Anything else, and any `schematic parity` issue, is a real problem: explain it, do not hide it in a count.

Do not edit KiCad files or move anything in the `.kicad_pcb` (CLAUDE.md rule 3). Do not claim a step is clean unless it exited 0.
