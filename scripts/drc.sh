#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p output
kicad-cli pcb drc --exit-code-violations --output output/drc.rpt hardware/macropad.kicad_pcb
