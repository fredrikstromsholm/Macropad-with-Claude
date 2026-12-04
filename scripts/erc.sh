#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p output
kicad-cli sch erc --exit-code-violations --output output/erc.rpt hardware/macropad.kicad_sch
