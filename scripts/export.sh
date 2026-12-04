#!/usr/bin/env bash
# Export Gerbers, drill files and the BOM into output/. Run erc.sh and drc.sh first.
set -euo pipefail
cd "$(dirname "$0")/.."
PCB=hardware/macropad.kicad_pcb
SCH=hardware/macropad.kicad_sch
[ -f "$PCB" ] && [ -f "$SCH" ] || { echo "Missing $PCB or $SCH" >&2; exit 2; }
mkdir -p output/gerbers
kicad-cli pcb export gerbers --output output/gerbers/ "$PCB"
kicad-cli pcb export drill --output output/gerbers/ "$PCB"
kicad-cli sch export bom --output output/bom.csv "$SCH"
echo "Wrote output/gerbers/ and output/bom.csv"
