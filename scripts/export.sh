#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p output/gerbers
kicad-cli pcb export gerbers --output output/gerbers/ hardware/macropad.kicad_pcb
kicad-cli pcb export drill --output output/gerbers/ hardware/macropad.kicad_pcb
kicad-cli sch export bom --output output/bom.csv hardware/macropad.kicad_sch
