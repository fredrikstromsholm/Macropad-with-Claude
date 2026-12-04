# Macropad with Claude

A 3x3 macropad with a rotary encoder and per-key RGB, built around a Seeed XIAO RP2040. The point of the project is to find out how far AI tools (here Claude Code) can get with hardware design: KiCad schematic and PCB, QMK firmware, and a case.

![Concept render of the macropad](docs/images/concept-render-hero.jpg)

*Concept render, not the real design. It is built from the spec with several guessed dimensions (see `mechanical/render/README.md`), not from the KiCad files, which do not exist yet.*

## Status

Early planning. The spec, pin map and part decisions are written down and checked against datasheets. No schematic, PCB or firmware yet.

## Where things are

- `CLAUDE.md`: project rules for Claude Code
- `docs/spec.md`: requirements, decisions and open questions
- `docs/pinmap.md`: XIAO pin assignments (the single source of truth)
- `docs/footprints.md`: footprint dimensions read from datasheets
- `docs/datasheets/`: reference PDFs
- `mechanical/render/`: script for the concept renders (Blender)
- `scripts/`: ERC, DRC and export helpers (need the KiCad project to run)
