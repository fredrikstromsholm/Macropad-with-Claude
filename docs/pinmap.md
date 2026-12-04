# Pin map: XIAO RP2040 (single source of truth)

**Status: UNVERIFIED.** The D-pin to GPIO mapping below is from memory. Verify every row against Seeed's official XIAO RP2040 pinout before drawing the schematic, then change this status line.

## Matrix: 3 rows x 4 columns

3x3 keys plus the encoder push button as a 4th column (only row 0 populated in that column). That costs 7 pins, not 6.

| Signal | XIAO pin | RP2040 GPIO (verify) |
|--------|----------|----------------------|
| ROW0   | D0       | GPIO26 |
| ROW1   | D1       | GPIO27 |
| ROW2   | D2       | GPIO28 |
| COL0   | D3       | GPIO29 |
| COL1   | D6       | GPIO0  |
| COL2   | D7       | GPIO1  |
| COL3 (encoder button) | D8 | GPIO2 |

Diode direction: start with COL2ROW in QMK. Confirm the diode orientation against the QMK docs before layout, since a flipped diode means dead keys.

## Matrix position map

| | COL0 | COL1 | COL2 | COL3 |
|---|---|---|---|---|
| ROW0 | SW1 | SW2 | SW3 | ENC_SW |
| ROW1 | SW4 | SW5 | SW6 | (empty) |
| ROW2 | SW7 | SW8 | SW9 | (empty) |

## Other signals

| Signal | XIAO pin | RP2040 GPIO (verify) | Notes |
|--------|----------|----------------------|-------|
| ENC_A  | D9  | GPIO4 | Internal pull-up in firmware |
| ENC_B  | D10 | GPIO3 | Internal pull-up in firmware |
| LED_DATA | D4 | GPIO6 | To first SK6812; may need a level shifter. D4 is also the default I2C SDA pin on this module. |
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
