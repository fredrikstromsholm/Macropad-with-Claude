---
description: Check that pin map, schematic and QMK firmware agree
---
Compare the three sources of truth and report every mismatch (CLAUDE.md rule 5):

1. `docs/pinmap.md`: rows, columns, encoder pins, LED pin, diode direction.
2. The schematic in `hardware/macropad.kicad_sch` (net names and which XIAO pin each net lands on). Use `kicad-cli sch export netlist` if helpful.
3. `firmware/`: `matrix_pins`, `diode_direction`, encoder pins, LED pin and the key order in the layout.

Output a table with one row per signal and a column per source, then list mismatches. Skip a source that does not exist yet and say that you skipped it. Do not edit anything; propose the fix and ask which source is right.
