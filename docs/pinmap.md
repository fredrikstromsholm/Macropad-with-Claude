# Pin map: XIAO RP2040 (single source of truth)

**Status: D-pin to GPIO mapping VERIFIED** (2026-12-04) against Seeed's official pinout sheet (`datasheets/xiao-rp2040-pinout-sheet.xlsx`, front-view pin diagram). All 11 D-pin to GPIO rows below match. Electrical assumptions (diode direction, LED level shifting) are still open, see `spec.md`.

## Matrix: 3 rows x 4 columns

3x3 keys plus the encoder push button as a 4th column (only row 0 populated in that column). That costs 7 pins, not 6.

| Signal | XIAO pin | RP2040 GPIO |
|--------|----------|----------------------|
| ROW0   | D0       | GPIO26 |
| ROW1   | D1       | GPIO27 |
| ROW2   | D2       | GPIO28 |
| COL0   | D3       | GPIO29 |
| COL1   | D6       | GPIO0  |
| COL2   | D7       | GPIO1  |
| COL3 (encoder button) | D8 | GPIO2 |

Diode direction: **COL2ROW** (checked against the QMK config docs, https://docs.qmk.fm/config_options, 2026-12-04). Per those docs, the diode's black mark (cathode) faces the rows, and the diode sits between the switch and the row. So for each key: column line -> switch -> diode anode, diode cathode -> row line. Use `"diode_direction": "COL2ROW"` in `keyboard.json`. A flipped diode means dead keys. The encoder push button follows the same rule, with its own diode.

## Matrix position map

| | COL0 | COL1 | COL2 | COL3 |
|---|---|---|---|---|
| ROW0 | SW1 | SW2 | SW3 | ENC_SW |
| ROW1 | SW4 | SW5 | SW6 | (empty) |
| ROW2 | SW7 | SW8 | SW9 | (empty) |

## Other signals

| Signal | XIAO pin | RP2040 GPIO | Notes |
|--------|----------|----------------------|-------|
| ENC_A  | D9  | GPIO4 | Internal pull-up in firmware |
| ENC_B  | D10 | GPIO3 | Internal pull-up in firmware |
| LED_DATA | D4 | GPIO6 | To first SK6812; level shifter recommended (VIH = 0.7 x VDD, see `spec.md`). D4 is also the default I2C SDA pin on this module. |
| (spare) | D5 | GPIO7 | Unused |

Pin budget: 10 of 11 GPIO used, 1 spare.

## Power

| Net | Source |
|-----|--------|
| 5V  | XIAO 5V pin (LED power) |
| 3V3 | XIAO 3V3 pin (not required unless something needs it) |
| GND | XIAO GND |

## Consistency rule

Schematic net names, KiCad pin assignments and QMK config (`matrix_pins`, encoder pins, LED pin) must all match this table. If you change one, update all three.
