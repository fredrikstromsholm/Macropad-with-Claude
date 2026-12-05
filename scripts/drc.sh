#!/usr/bin/env bash
# Run DRC (including schematic parity) on the PCB and print the report.
# Exit code: 0 clean, 2 missing file, anything else = kicad-cli found violations (it returned 5 on 2026-12-05).
set -uo pipefail
cd "$(dirname "$0")/.."
PCB=hardware/macropad.kicad_pcb
[ -f "$PCB" ] || { echo "Missing $PCB" >&2; exit 2; }
mkdir -p output
kicad-cli pcb drc --severity-all --schematic-parity --exit-code-violations --output output/drc.rpt "$PCB"
rc=$?
cat output/drc.rpt
exit $rc
