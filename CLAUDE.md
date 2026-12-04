# Macropad PCB

Personal hobby project: a macropad PCB built around a Seeed XIAO RP2040 module, designed with AI assistance in KiCad, with QMK firmware. The goal is learning how well AI tools handle hardware development, so explain your reasoning when making design decisions.

## Spec (source of truth: docs/spec.md)

- Controller: Seeed XIAO RP2040 on headers/sockets. USB-C is on the module itself.
- Keys: 3x3, MX-style hot-swap sockets, one diode per key (matrix, diodes on the row/column side as chosen in docs/pinmap.md).
- Extras: one rotary encoder with push button (button sits in the matrix as a 4th column) and 9x SK6812 MINI-E per-key RGB LEDs on one data pin. No OLED in v1. The XIAO exposes only about 11 usable GPIO pins, and 10 are used.
- Board: 2-layer, hobby fab (JLCPCB or similar).
- Firmware: QMK.

If the spec files and the actual design disagree, stop and point it out rather than silently picking one.

## Repo layout

- `docs/spec.md`, `docs/pinmap.md`: requirements and the row/column/extra -> XIAO pin map. **The pin map is the single source of truth.** Schematic and QMK config must match it.
- `docs/footprints.md`: footprint dimensions read from the datasheets (encoder, hot-swap socket). Use them to check footprints.
- `docs/datasheets/`: reference PDFs (XIAO pinout, switch and socket, diode).
- `hardware/`: KiCad project (`.kicad_pro`, `.kicad_sch`, `.kicad_pcb`) and project-local libraries in `hardware/libs/`.
- `firmware/`: QMK keyboard definition and keymap.
- `mechanical/`: plate and case files. `mechanical/render/` holds the Blender script for concept renders. **The renders are illustrative only**: they are not built from the KiCad design and contain guessed dimensions (listed in `mechanical/render/README.md`). Never take measurements from them.
- `scripts/`: helper scripts (ERC, DRC, export).
- `output/`: generated Gerbers, BOM, position files. Do not hand-edit.

## Rules

1. **Never guess a pinout, footprint, or part value.** Read the datasheet in `docs/datasheets/`. If you cannot verify something, say so explicitly and mark it as unverified instead of filling it in.
2. **Run checks after every change** to the schematic or PCB: ERC (`kicad-cli sch erc`) and DRC (`kicad-cli pcb drc`), via `scripts/`. Fix errors before reporting back. Summarize warnings and say which ones are safe to ignore and why.
3. **Layout is mostly done by hand in the KiCad GUI.** Do not rewrite or reposition items in `.kicad_pcb` unless asked. Prefer small, targeted edits to files, and never regenerate a whole KiCad file from scratch.
4. **Edit KiCad files only when KiCad is closed**, and tell me when I need to reopen the project.
5. **Keep schematic, pin map and firmware consistent.** After changing any one of them, check the other two.
6. Use project-local libraries for any new symbols or footprints, and note where each came from.
7. Prefer simple, common, easy-to-source parts (through-hole where reasonable, widely stocked at the fab).
8. Ask before ordering-related decisions: board outline, mounting holes, finish, and BOM changes.

## Conventions

- KiCad version: 9.0.9. Use `kicad-cli` for exports and checks.
- Net names: lowercase with underscores, e.g. `row0`, `col0`, `enc_a`, `enc_b`, `led_data`.
- Reference designators: standard (SW1.., D1.., U1, J1..). Keep key numbering consistent between the schematic and the QMK matrix.
- Commit messages: short, imperative, one logical change each (e.g. "Add key matrix schematic").

## Common commands

- ERC: `kicad-cli sch erc hardware/macropad.kicad_sch`
- DRC: `kicad-cli pcb drc hardware/macropad.kicad_pcb`
- Gerbers: `kicad-cli pcb export gerbers -o output/ hardware/macropad.kicad_pcb`
- Drill files: `kicad-cli pcb export drill -o output/ hardware/macropad.kicad_pcb`
- BOM: `kicad-cli sch export bom -o output/bom.csv hardware/macropad.kicad_sch`
- Firmware build: `qmk compile -kb <keyboard-name> -km default`

Check `kicad-cli --help` for the exact flags in the installed version, since they can differ between releases.

## Working style

- Before big changes, state the plan briefly and wait for confirmation.
- Explain why, not just what: this is a learning project.
- When something is uncertain or you made an assumption, flag it clearly at the end of your reply.
