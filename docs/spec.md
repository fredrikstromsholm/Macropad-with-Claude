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

- Level shifter (e.g. 74AHCT1G125) between the 3.3 V XIAO LED pin and the 5 V SK6812 data input, or try without. Decide after checking the SK6812 MINI-E datasheet (logic-high threshold vs 3.3 V).
- Diode package (through-hole vs SMD) and whether to hand-solder or use JLCPCB assembly.
- Board outline, mounting holes, and case approach (3D-printed vs laser-cut plate).
- Encoder part number and footprint.

## Power notes

- LEDs run from the XIAO 5 V pin (USB VBUS). Nine LEDs at full white may exceed what USB should supply. Cap brightness in QMK.
- Verify the XIAO 5 V pin behavior and any current limits in Seeed's documentation.

## Out of scope for v1

OLED, wireless, bare RP2040 design, per-key rotary layers beyond QMK defaults.
