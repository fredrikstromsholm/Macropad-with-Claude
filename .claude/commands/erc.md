---
description: Run ERC on the schematic and summarize the result
---
Run `scripts/erc.sh` and read `output/erc.rpt`.

Report: the number of errors and warnings, each distinct violation in plain words, and for every warning whether it is safe to ignore and why. Fix errors before reporting back, as long as the fix is a small targeted edit (CLAUDE.md rules 2 and 3). If `hardware/macropad.kicad_sch` does not exist yet, say so instead of guessing. Do not claim the schematic is clean unless the script exited 0.
