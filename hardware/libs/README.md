# Project-local library

Nickname `macropad`, registered in `hardware/sym-lib-table` and `hardware/fp-lib-table` (relative to the project via `${KIPRJMOD}`).
**Generated** by `scripts/build_library.py` (it filters or patches third-party files rather than retyping them), then round-tripped through `kicad-cli` so the files are in KiCad's own format. Checked by `scripts/check_footprints.py` against `docs/footprints.md`. Change the script and rebuild rather than editing these files by hand: rebuilding overwrites hand edits made in the KiCad library editors.

`hardware/sym-lib-table` also lists the five **stock** symbol libraries the schematic uses (`Device`, `Diode`, `Switch`, `power`, `74xGxx`, through `${KICAD9_SYMBOL_DIR}`) because this machine has no global `sym-lib-table`. Footprints from the stock `Diode_SMD`, `Capacitor_SMD`, `Resistor_SMD` and `Package_TO_SOT_SMD` come from the global footprint table.

## Symbols (`macropad.kicad_sym`)

| Symbol | Source |
|--------|--------|
| `XIAO_RP2040` | Written for this project. Pin numbers follow the Seeed footprint, names follow the front-view image in `docs/datasheets/xiao-rp2040-pinout-sheet.xlsx`. Drawn like the front view, USB-C at the top. |
| `SK6812MINI-E` | Written for this project. Pins from `docs/datasheets/sk6812mini-e-rev04-akizuki.pdf` section 5 (1 VDD, 2 DOUT, 3 GND, 4 DIN), not the plain SK6812MINI's numbering. Reference prefix `LED`. |

## Footprints (`macropad.pretty/`)

| Footprint | Derived from | License / notes |
|-----------|--------------|-----------------|
| `XIAO_RP2040_DIP_THT` | `docs/datasheets/reference/XIAO-RP2040-DIP.kicad_mod`, Seeed-Studio/OPL_Kicad_Library | CC BY-SA 4.0, share-alike applies to this file. Changes: SMD (castellation) pads and 3D model references removed, `attr through_hole`. |
| `SW_MX_HotSwap_Kailh_CPG151101S11_1u` | `docs/datasheets/reference/SW_MX_HS_CPG151101S11_1u.kicad_mod`, ebastler/marbastlib | CERN-OHL-P-2.0, keep the notice. Changes: renamed, 3D model reference removed. **Place on B.Cu.** |
| `RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm_Tabs11.0` | KiCad stock `Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm` | CC BY-SA 4.0 with KiCad's library exception. Change: the two `MP` slots moved from y=-3.1 / 8.1 to -3.0 / 8.0, so the centers are 11.0 apart (Drawing No. 3, `docs/datasheets/alps-ec11e-catalog.pdf` page 2). 3D model reference removed. |
| `LED_SK6812MINI-E_ReverseMount` | Written for this project from datasheet p.4 sections 4 to 6, cut-out and pad position cross-checked with KiCad merge request 3331 (community, not merged) | Pads **1.3 x 0.82 at x = +/-2.75** (the community footprint has 1.6 long at +/-2.6, pulled back 0.3 here so copper stays 0.3 mm from the cut-out). Cut-out 3.6 x 3.2, r0.2, on Edge.Cuts inside the footprint. Pads drawn in the datasheet bottom-view frame, **place on B.Cu**. |

No 3D models are attached: the KiCad 3D model directory is not installed on this machine.

## Unverified

- Which face of the SK6812MINI-E emits light (`docs/spec.md`). The pad numbering itself was cross-checked on 2026-12-06 against Adafruit's NeoKey Breakout and agrees (`docs/footprints.md`); the face was not.
- The fab's minimum inner corner radius for the cut-out (JLCPCB's capabilities page does not state one; ask them or add corner reliefs). Copper-to-edge is checked: JLCPCB states >= 0.2 mm for routed edges and slots, and the board DRC minimum is 0.3 mm (see `docs/spec.md`).
- The Kailh `-16` suffix; the socket's 2.90 mm locating pegs vs the 3.9878 center hole (marbastlib uses one center hole and two 1.75 holes, `docs/footprints.md`).
- Encoder channel order (which of A and B leads) is untested.
