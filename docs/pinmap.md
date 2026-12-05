# Pin map: XIAO RP2040 (single source of truth)

**Status: D-pin to GPIO mapping VERIFIED** (2026-12-04) against Seeed's official pinout sheet (`datasheets/xiao-rp2040-pinout-sheet.xlsx`, front-view pin diagram). All 11 D-pin to GPIO rows below match. Diode direction and the LED level shifter are decided, see `spec.md` (Decisions and LED chain).

## Matrix: 3 rows x 4 columns

3x3 keys plus the encoder push button as a 4th column (only row 0 populated in that column). That costs 7 pins, not 6.

| Signal | XIAO pin | RP2040 GPIO |
|--------|----------|----------------------|
| row0   | D0       | GPIO26 |
| row1   | D1       | GPIO27 |
| row2   | D2       | GPIO28 |
| col0   | D3       | GPIO29 |
| col1   | D6       | GPIO0  |
| col2   | D7       | GPIO1  |
| col3 (encoder button) | D8 | GPIO2 |

Diode direction: **COL2ROW** (checked against the QMK config docs, https://docs.qmk.fm/config_options, 2026-12-04). Per those docs, the diode's black mark (cathode) faces the rows, and the diode sits between the switch and the row. So for each key: column line -> switch -> diode anode, diode cathode -> row line. Use `"diode_direction": "COL2ROW"` in `keyboard.json`. A flipped diode means dead keys. The encoder push button follows the same rule, with its own diode.

## Matrix position map

| | col0 | col1 | col2 | col3 |
|---|---|---|---|---|
| row0 | SW1 | SW2 | SW3 | enc_sw |
| row1 | SW4 | SW5 | SW6 | (empty) |
| row2 | SW7 | SW8 | SW9 | (empty) |

## Other signals

| Signal | XIAO pin | RP2040 GPIO | Notes |
|--------|----------|----------------------|-------|
| enc_a  | D9  | GPIO4 | Internal pull-up in firmware |
| enc_b  | D10 | GPIO3 | Internal pull-up in firmware |
| led_data | D4 | GPIO6 | To the 74AHCT1G125 input (see LED chain nets below). D4 is also the default I2C SDA pin on this module. |
| (spare) | D5 | GPIO7 | Unused |

Pin budget: 10 of 11 GPIO used, 1 spare.

## LED chain nets

These are not XIAO pins, but the schematic must use these names. Lowercase, per the `CLAUDE.md` convention.

| Net | From | To |
|-----|------|----|
| `led_data`    | XIAO D4 (GPIO6) | 74AHCT1G125 pin 2 (A) |
| `led_data_5v` | 74AHCT1G125 pin 4 (Y) | series resistor (about 500 ohm, see `spec.md`) |
| `led_din1`    | series resistor | LED 1 DIN (pin 4) |
| `led_din2` .. `led_din9` | LED n DOUT (pin 2) | LED n+1 DIN (pin 4) |
| (no connect)  | LED 9 DOUT | - |

74AHCT1G125 pin 1 (~OE) goes to GND, pin 5 (VCC) to 5V, pin 3 to GND. "LED n" is the n-th LED in the chain, with reference designator `LEDn` (`LED1`..`LED9`). The chain order (which key each LED sits under) is decided during layout, and QMK's RGB matrix config must follow it.

## Power

| Net | Source |
|-----|--------|
| 5V  | XIAO 5V pin (LED power) |
| 3V3 | XIAO 3V3 pin (not required unless something needs it) |
| GND | XIAO GND |

## Consistency rule

Schematic net names, KiCad pin assignments and QMK config (`matrix_pins`, encoder pins, LED pin) must all match this table. If you change one, update all three.
