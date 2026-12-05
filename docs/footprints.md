# Footprint dimensions (read from datasheets)

Values below were read from the drawings on 2026-12-04. Everything is in mm. Use these to check a footprint, not to replace one. Per `CLAUDE.md` rule 6, new footprints go in `hardware/libs/` with their source noted.

## Alps EC11E15244B2 (encoder with push switch)

Source: `datasheets/alps-ec11e-catalog.pdf`, page 2, **Drawing No. 3** (this part is listed under drawing 3 in the product list). Viewed from the mounting side.

- Encoder pins **A, C, B**: one row of three, 2.5 apart (A to B is 5), C in the middle.
- Push switch pins **D, E**: one row of two, 5 apart, centered over C.
- Distance between the A/C/B row and the D/E row: 7.5 + 7 = **14.5** (via the centerline of the mounting tabs).
- Two mounting tabs on the centerline. Slots are **1.5** wide (along the line joining them) x **2.6** long (tolerance +0.1/0). The **12.5 +/- 0.05** dimension runs from the **outer edge to outer edge** of the two slots (re-checked at 300 dpi on 2026-12-04), so slot **centers are 11.0 apart** and the inner edges are 9.5 apart.
- Pin holes: 5 holes, **diameter 1.0 (+0.1/0)**. General tolerance +/- 0.1.
- Shaft: diameter 6, 20 long (flat), body height 7.5 max, push travel 1.5.
- Switch symbol: D to E closes when pushed. Which of A and B is which channel is not stated on the drawing, so check this in firmware or by testing.

## Kailh CPG151101S11-1 (MX hot-swap socket)

Source: `datasheets/kailh-cpg151101s11-1-spec.pdf`, page 1 (part drawing) and page 9 (recommended PCB layout; page 9 says single-face board, T = 1.6). Tolerance +/- 0.05.

- Two solder pads, each **2.55 x 2.5**.
- Two round holes, **diameter 3.00**, centers **6.35** apart horizontally and **2.54** vertically. This matches the MX pin positions.
- Pad position relative to each hole is only given as the 2.55 pad width. The exact offset is not dimensioned, so take it from a known-good community footprint and check against this list.
- Body about 14.5 x 5.9 x 3.05. Locating pegs diameter 2.90 +/- 0.05.

## SK6812MINI-E (RGB LED, reverse mount)

Source: `datasheets/sk6812mini-e-rev04-akizuki.pdf`, page 4, sections 4 to 6. The rev02 Adafruit copy, page 4, is identical. Tolerance +/- 0.1 unless noted.

- Pinout (section 5): **1 VDD, 2 DOUT, 3 GND, 4 DIN**. In the top view, pins 1 and 2 are on the left (1 above 2) and pins 4 and 3 are on the right (4 above 3). Pin 3 (GND) has a chamfered corner ("C角"), which also marks the body.
- Body **3.2 x 2.8**, overall length over the leads **5.88**. Each lead sticks out **1.34** past the body and is **0.68** wide.
- Height **1.78** in total: **0.84** above the lead plane and 0.94 below it. The part below the leads is what goes into the PCB cut-out.
- Recommended PCB layout (section 6): four pads, each **1.80 long x 0.82 wide**, with a **0.68** gap between the upper and lower pad on each side (pad pitch 0.82 + 0.68 = 1.50). The GND pad and the outline have a chamfered corner.
- **Unverified**: the thick outline between the pads looks like the board cut-out, but it is not labelled and has no dimensions. If it matches the 3.2 x 2.8 body, the pads would run from x = +/-1.60 to +/-3.40. That is inferred, not dimensioned. Also, the datasheet does not say which face emits light, so the reverse-mount orientation comes from common use. Check both against a known-good community footprint before ordering boards.

## Stock KiCad 9.0.9 libraries (checked 2026-12-04)

What `/usr/share/kicad/` already provides, and what has to be made in `hardware/libs/` (`CLAUDE.md` rule 6).

| Part | Symbol | Footprint |
|------|--------|-----------|
| XIAO RP2040 | **missing**, make it from `datasheets/xiao-rp2040-pinout-sheet.xlsx` | **missing**, make it |
| Kailh MX hot-swap socket | `Switch:SW_Push` or similar (generic) | **missing**, make it (`Button_Switch_Keyboard.pretty` has no hot-swap footprint) |
| SK6812MINI-E | **do not use `LED:SK6812MINI`**: its pin numbers are 1 DOUT, 2 VSS, 3 DIN, 4 VDD, which differ from the MINI-E (1 VDD, 2 DOUT, 3 GND, 4 DIN). Make a project-local symbol. | **missing**: `LED_SK6812MINI_PLCC4_3.5x3.5mm` is the plain MINI, a different package. Make it. |
| 74AHCT1G125 | `74xGxx:74AHCT1G125` (pins 1 ~OE, 2 A, 3 GND, 4 Y, 5 VCC, matching TI). Confirm the pins again when placing it. | `Package_TO_SOT_SMD:SOT-23-5` |
| Alps EC11E with switch | generic `Device:RotaryEncoder_Switch` | `Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm`. Checked: A/C/B 2.5 pitch, S1/S2 5 apart and centered on C, rows 14.5 apart, tabs 7.5 from the A/C/B row, all **OK**. Mismatch: tab slot **centers are 11.2 apart vs 11.0 in Drawing No. 3**, so each slot sits 0.1 mm too far out (outer edges 12.7 vs 12.5). The stock footprint was drawn from a different Alps part (EC11E15204A3). **Decided 2026-12-05: make a project-local copy with 11.0 in `hardware/libs/`**, noting the stock footprint as its starting point. |
| 1N4148W | `Diode:1N4148W` (pin order to be checked against the datasheet) | `Diode_SMD:D_SOD-123` |

## Not covered by these datasheets

- The **MX switch** itself (central 4 mm hole, 1.5 mm pin holes, 14 mm plate cutout). Source this when choosing the switch.
- **SOT-23-5** and **SOD-123** land patterns: use the stock KiCad footprints. TI's DBV land pattern is in `datasheets/74ahct1g125-ti.pdf` if a cross-check is wanted.
