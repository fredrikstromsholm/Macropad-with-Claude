# Macropad with Claude

A 3x3 macropad with a rotary encoder and per-key RGB, built around a Seeed XIAO RP2040. The point of the project is to find out how far AI tools (here Claude Code) can get with hardware design: KiCad schematic and PCB, QMK firmware, and a case.

![Concept render of the macropad](docs/images/concept-render-hero.jpg)

*Concept render, not the real design. It is built from the spec with several guessed dimensions (see `mechanical/render/README.md`), not from the KiCad files. It still shows an older layout (encoder top right, wedge case) that no longer matches the recorded decisions.*

## Status

Design stage. Done: spec, pin map and part decisions (checked against datasheets), project-local symbols and footprints, the schematic (ERC clean), and a QMK keyboard that compiles (never flashed). The PCB has its 43 footprints imported but is not laid out yet (no outline, placement or routing). Not built or tested on hardware.

## Where things are

- `CLAUDE.md`: project rules for Claude Code
- `docs/spec.md`: requirements, decisions and open questions
- `docs/pinmap.md`: XIAO pin assignments (the single source of truth)
- `docs/footprints.md`: footprint dimensions read from datasheets
- `docs/datasheets/`: reference PDFs
- `mechanical/render/`: script for the concept renders (Blender)
- `hardware/`: KiCad 9.0.9 project and the project-local library
- `firmware/`: QMK keyboard definition and default keymap
- `scripts/`: library, schematic, ERC, DRC, footprint, pin map and post-layout checks, and the export helper
