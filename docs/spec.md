# Macropad spec (v1)

Personal hobby project, learning how well AI tools handle hardware development.

## Requirements

- Controller: Seeed XIAO RP2040 module on headers/sockets (USB-C on the module).
- Keys: 3x3, MX-style hot-swap sockets, one diode per key (1N4148W, SOD-123, see Decisions).
- Rotary encoder with push button (Alps EC11E15244B2, see Decisions). The push button sits in the matrix as an extra column, with its own diode.
- RGB: 9x SK6812 MINI-E, one under each key, single data line chained in series.
- No OLED in v1. (Note: using D4 for LED data means the I2C pair is not fully free. See pinmap.md.)
- Board: 2-layer, JLCPCB or similar.
- Firmware: QMK. Tools: KiCad 9.0.9.

## Decisions

| Date | Decision | Reason | Source |
|------|----------|--------|--------|
| 2026-12-04 | Pin map D-pin to GPIO verified | Matches Seeed's official pinout | `datasheets/xiao-rp2040-pinout-sheet.xlsx` |
| 2026-12-04 | Diode direction COL2ROW | Per QMK docs the diode cathode (black mark) faces the rows | `pinmap.md`, https://docs.qmk.fm/config_options |
| 2026-12-04 | Level shifter on LED data, 74AHCT1G125 as the working choice | SK6812MINI-E needs VIH = 0.7 x VDD = 3.5 V at 5 V, XIAO outputs 3.3 V. The 74AHCT1G125 accepts VIH = 2 V on a 4.5 to 5.5 V supply and outputs about VCC. Pinout (DBV SOT-23-5): 1 OE, 2 A, 3 GND, 4 Y, 5 VCC. OE is active low, tie it to GND. Power it from the LED 5 V. | `datasheets/sk6812mini-e-rev04-akizuki.pdf` (section 10), `datasheets/74ahct1g125-ti.pdf` (TI version; other makers not checked) |
| 2026-12-04 | Diodes: SOD-123 1N4148W, hand-soldered, no JLCPCB assembly in v1 | Sockets and LEDs are SMD anyway, so the board is hand-assembled either way. Departs slightly from the through-hole preference in `CLAUDE.md` rule 7; revisit if hand-soldering SOD-123 is a problem. | `datasheets/1n4148w-*.pdf` |
| 2026-12-04 | Encoder: Alps EC11E15244B2 (30 detents, 15 pulses, 1.5 mm push) | Common 30-detent push-switch version with a firm click. Chosen from the six push-switch variants in the catalog. | `datasheets/alps-ec11e-catalog.pdf`, footprint in `footprints.md` |
| 2026-12-04 | Kailh socket: use the CPG151101S11-1 spec as the reference | The `-16` datasheet was not found. The `-16` suffix is unverified and assumed to be a packaging code. Re-check the variant when buying. | `datasheets/kailh-cpg151101s11-1-spec.pdf` |

## Open decisions

- Board outline, mounting holes, and case approach (3D-printed vs laser-cut plate). Ask before deciding (`CLAUDE.md` rule 8). The concept renders in `mechanical/render/` use a 7 degree wedge with a 3 mm wall as a placeholder only.
- LED placement relative to the switch (top side vs reverse-mounted through the PCB). Not decided; the SK6812MINI-E mechanical drawing in the datasheet has not been read yet.
- Level shifter package (SOT-23-5 vs SC-70).
- Diode manufacturer (ratings differ between makers).
- Footprints: encoder and socket dimensions are listed in `footprints.md`, but no footprint has been built or checked in KiCad yet.

## To do before drawing the LED chain

These are common practice for addressable LEDs, not yet checked against the SK6812 or 74AHCT1G125 datasheets. Verify in the datasheet application circuits first.

- A decoupling capacitor at each LED.
- A bulk capacitor near the first LED.
- A series resistor on the data line.
- The 74AHCT1G125 needs at least 4.5 V. USB VBUS can sag below that under load or through a long cable, so check the margin.

## Power notes

- LEDs run from the XIAO 5 V pin (USB VBUS). Nine LEDs at full white may exceed what USB should supply. Cap brightness in QMK.
- SK6812MINI-E supply range is 3.7 to 5.5 V; the datasheet lists a 12 mA version, roughly 36 mA per LED at full white (about 324 mA for nine). Unverified estimate, check against the datasheet before sizing power.
- VERIFIED (2026-12-04, XIAO RP2040 v1.3 schematic at high zoom, `datasheets/xiao-rp2040-schematic-v1.3.pdf`): the 5V header pin (J4 pin 7) is wired directly to the USB VBUS net. The only diode (D2, NRS0320MW2T1G) sits between VBUS and the 3.3 V regulator input, not in the path to the 5V pin. No fuse or current limiter is shown on this sheet, so the supply limit is whatever the USB host provides. The 3V3 pin is the RS3236-3.3 regulator output; its current limit was not checked and the 3V3 rail is not used.

## Out of scope for v1

OLED, wireless, bare RP2040 design, per-key rotary layers beyond QMK defaults.
