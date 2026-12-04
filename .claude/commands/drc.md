---
description: Run DRC (with schematic parity) on the PCB and summarize the result
---
Run `scripts/drc.sh` and read `output/drc.rpt`.

Report: the number of errors and warnings, grouped by type, and which are safe to ignore and why. Parity violations mean the PCB and schematic disagree; point them out, do not silently pick one. Do not move or rewrite anything in the `.kicad_pcb` (layout is done by hand, CLAUDE.md rule 3). If `hardware/macropad.kicad_pcb` does not exist yet, say so.
