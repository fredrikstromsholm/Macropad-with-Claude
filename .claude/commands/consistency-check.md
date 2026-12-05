---
description: Check that pin map, schematic and QMK firmware agree
---
Run `python3 scripts/check_pinmap.py` (CLAUDE.md rule 5). It exports a netlist with `kicad-cli` and compares three sources of truth:

1. `docs/pinmap.md`: rows, columns, encoder pins, LED pin, diode direction, matrix position map. It also checks the D-pin to GPIO rows against `docs/datasheets/xiao-rp2040-pinout-sheet.xlsx`.
2. The schematic `hardware/macropad.kicad_sch`: which XIAO pad each net lands on, COL2ROW topology of every key and diode, encoder pins, LED chain, power nets.
3. `firmware/macropad/keyboard.json`: `matrix_pins`, `diode_direction`, encoder pins, WS2812 pin, layout positions. The script prints `SKIP` if this file does not exist yet.

Report a table with one row per signal and a column per source (pin map, schematic, firmware), then list every FAIL line with its detail. A SKIP means a source was not compared, so say which one. If the exit code is 0 and nothing was skipped, say all three sources agree; otherwise do not claim consistency.

Do not edit anything. For each mismatch, propose the fix and ask which source is right. Note that KiCad names root-sheet local-label nets with a leading `/` (e.g. `/row0`); the script strips it.

If the script cannot load the schematic or `kicad-cli` is missing or not 9.0.9, say so instead of guessing.
