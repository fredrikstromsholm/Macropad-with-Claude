# Macropad spec (v1)

Personal hobby project, learning how well AI tools handle hardware development.

## Requirements

- Controller: Seeed XIAO RP2040 module on headers/sockets (USB-C on the module).
- Keys: 3x3, MX-style hot-swap sockets, one diode per key (1N4148-type, SOD-123 or through-hole, TBD).
- Rotary encoder with push button (EC11-style). The push button sits in the matrix as an extra column, with its own diode.
- RGB: 9x SK6812 MINI-E, one under each key, single data line chained in series.
- No OLED in v1. (Note: using D4 for LED data means the I2C pair is not fully free. See pinmap.md.)
- Board: 2-layer, JLCPCB or similar.
- Firmware: QMK. Tools: KiCad 9.0.9.

## Open decisions

- Level shifter (e.g. 74AHCT1G125) between the 3.3 V XIAO LED pin and the 5 V SK6812 data input. **Datasheet finding (2026-12-04):** SK6812MINI-E input-high threshold is VIH = 0.7 x VDD, which is 3.5 V at VDD = 5.0 V (`datasheets/sk6812mini-e-rev04-akizuki.pdf`, section 10). A 3.3 V signal is below that, so driving it directly is out of spec. **DECIDED (2026-12-04): use a level shifter**, 74AHCT1G125 as the working choice. Checked against the TI SN74AHCT1G125 datasheet (`datasheets/74ahct1g125-ti.pdf`; another maker's version, e.g. Nexperia, was not checked): supply 4.5 to 5.5 V, VIH = 2 V minimum so a 3.3 V input is valid, output swings to about VCC, which clears the SK6812 threshold of 3.5 V. Pinout (DBV SOT-23-5): 1 OE, 2 A, 3 GND, 4 Y, 5 VCC. OE is active low, so tie it to GND. Power it from the same 5 V as the LEDs. Package for the board (SOT-23-5 vs SC-70 vs other) not chosen yet.
- Diode package: DECIDED (2026-12-04) SOD-123 1N4148W, hand-soldered (no JLCPCB assembly in v1). Reason: the hot-swap sockets and LEDs are SMD anyway, so the board is hand-assembled either way, and SOD-123 is the common keyboard choice. This departs slightly from the "through-hole where reasonable" rule; revisit if hand-soldering SOD-123 is a problem. Datasheets: `datasheets/1n4148w-*.pdf`. Manufacturer to buy from is not chosen (ratings differ between makers).
- Board outline, mounting holes, and case approach (3D-printed vs laser-cut plate).
- Encoder part number and footprint. Candidates with push switch from the Alps EC11E catalog (`datasheets/alps-ec11e-catalog.pdf`): EC11E09244BS, EC11E15244G1 (0.5 mm push travel), EC11E09244AQ, EC11E15244B2 (1.5 mm), EC11E18244AU, EC11E18244A5. DECIDED (2026-12-04): EC11E15244B2 (30 detents, 15 pulses, 1.5 mm push). The footprint still has to be read from the catalog drawing before it is used.
- Kailh hot-swap socket: DECIDED (2026-12-04) to use `datasheets/kailh-cpg151101s11-1-spec.pdf` (CPG151101S11-1) as the reference. A separate `-16` datasheet was not found; the `-16` suffix is unverified and assumed to be a packaging/batch code. Footprint dimensions must still be read from the drawing in the spec before the footprint is used. Re-check the variant when buying.

## Power notes

- LEDs run from the XIAO 5 V pin (USB VBUS). Nine LEDs at full white may exceed what USB should supply. Cap brightness in QMK.
- SK6812MINI-E supply range is 3.7 to 5.5 V; the datasheet lists a 12 mA version, roughly 36 mA per LED at full white (about 324 mA for nine). Unverified estimate, check against the datasheet before sizing power.
- VERIFIED (2026-12-04, XIAO RP2040 v1.3 schematic at high zoom, `datasheets/xiao-rp2040-schematic-v1.3.pdf`): the 5V header pin (J4 pin 7) is wired directly to the USB VBUS net. The only diode (D2, NRS0320MW2T1G) sits between VBUS and the 3.3 V regulator input, not in the path to the 5V pin. No fuse or current limiter is shown on this sheet, so the supply limit is whatever the USB host provides. The 3V3 pin is the RS3236-3.3 regulator output; its current limit was not checked and the 3V3 rail is not used.

## Out of scope for v1

OLED, wireless, bare RP2040 design, per-key rotary layers beyond QMK defaults.
