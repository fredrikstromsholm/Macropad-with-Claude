#!/usr/bin/env bash
# Run ERC on the schematic and print the report. Exit code: 0 clean, 1 violations, 2 missing file.
set -uo pipefail
cd "$(dirname "$0")/.."
SCH=hardware/macropad.kicad_sch
[ -f "$SCH" ] || { echo "Missing $SCH" >&2; exit 2; }
mkdir -p output
kicad-cli sch erc --severity-all --exit-code-violations --output output/erc.rpt "$SCH"
rc=$?
cat output/erc.rpt
exit $rc
