# Macropad (Seeed XIAO RP2040) — project rules

Experiment: design a hardware macropad end-to-end with Claude Code (KiCad + QMK + mechanical).

## Layout
- `docs/spec.md` — requirements and decisions (source of truth; update when decisions change)
- `docs/pinmap.md` — matrix rows/cols -> XIAO pins (must match schematic and firmware)
- `docs/datasheets/` — reference PDFs
- `hardware/` — KiCad project (`macropad.kicad_*`), project-local libs in `hardware/libs/`
- `firmware/` — QMK keyboard folder (`keyboard.json`, `keymap.c`)
- `mechanical/` — plate and case files
- `scripts/` — `erc.sh`, `drc.sh`, `export.sh`
- `output/` — generated artifacts (gitignored)

## Rules
- Read `docs/spec.md` and `docs/pinmap.md` before changing hardware or firmware.
- Pin assignments live in ONE place (`docs/pinmap.md`); keep schematic and `keyboard.json` in sync with it.
- Run `scripts/erc.sh` after schematic changes and `scripts/drc.sh` after PCB changes; don't claim success without output.
- Use project-local symbols/footprints in `hardware/libs/`; don't edit KiCad stock libraries.
- Never guess part dimensions or pinouts — cite a datasheet in `docs/datasheets/` or ask.
- Commit small, focused changes; don't commit `output/`.
