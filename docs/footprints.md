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
- Pad position relative to each hole is only given as the 2.55 pad width in the datasheet. The offset below comes from a community footprint, not from the datasheet (see "Cross-check" next).
- **Cross-check with marbastlib** (`datasheets/reference/SW_MX_HS_CPG151101S11_1u.kicad_mod`, CERN-OHL-P-2.0, read 2026-12-05): same part number. Pad **2.55 x 2.5**, holes **3.0** (pad 3.3), holes **6.35** apart horizontally and **2.54** vertically. All three agree with this datasheet. The offset the datasheet leaves out: each 2.55 x 2.5 pad is centered **3.55 mm outward** (along x, away from the other hole) from its hole center, on the same y, with a small 1.65 x 2.5 copper bridge between the hole pad and the big pad. Switch center hole 3.9878 and pegs 1.75 (rounded values of the MX 4.0 / 1.7).
- **Flip direction in KiCad:** this footprint expects a **left-right** flip when it goes to B.Cu (the check script shows its holes are the x-mirror of the MX contacts). The KiCad config on this machine has `"flip_left_right": false` in `~/.config/kicad/9.0/pcbnew.json`, which I **believe** means flips are top-to-bottom, so a socket flipped with F would land with its holes mirrored north to south and need a 180 degree rotation. **Unverified**: a test with KiCad's Python module crashed (segfault, headless). Flip one socket in KiCad and compare its holes with the switch pins, or switch the flip direction in the PCB editor preferences. An LED footprint is fine either way, because a 180 degree rotation does not change which pad is which.
- **Mounting side:** that footprint's pad x positions are mirrored compared with the MX contact pins, which means it is meant to be placed on the **bottom** layer (KiCad mirrors it on flip). So the sockets go on the back of the board, as is normal for hot-swap. Plan the schematic and layout accordingly.
- Body about 14.5 x 5.9 x 3.05. Locating pegs diameter 2.90 +/- 0.05.

## SK6812MINI-E (RGB LED, reverse mount)

Source: `datasheets/sk6812mini-e-rev04-akizuki.pdf`, page 4, sections 4 to 6. The rev02 Adafruit copy, page 4, is identical. Tolerance +/- 0.1 unless noted.

- Pinout (section 5): **1 VDD, 2 DOUT, 3 GND, 4 DIN**. In the top view, pins 1 and 2 are on the left (1 above 2) and pins 4 and 3 are on the right (4 above 3). Pin 3 (GND) has a chamfered corner ("C角"), which also marks the body.
- Body **3.2 x 2.8**, overall length over the leads **5.88**. Each lead sticks out **1.34** past the body and is **0.68** wide.
- Height **1.78** in total: **0.84** above the lead plane and 0.94 below it. The part below the leads is what goes into the PCB cut-out.
- Recommended PCB layout (section 6): four pads, each **1.80 long x 0.82 wide**, with a **0.68** gap between the upper and lower pad on each side (pad pitch 0.82 + 0.68 = 1.50). The GND pad and the outline have a chamfered corner.
- The thick outline between the pads in section 6 has no dimension. Measured by scale from the drawing it is about **3.2 x 2.8**, the same as the body, with the pads starting at its edge (inner edge x = +/-1.6, outer edge +/-3.4).
- **Community cross-check** (read 2026-12-05, not downloaded): KiCad's open (not merged as of 2026-12-05) merge request "Add SK6812MINI-E", https://gitlab.com/kicad/libraries/kicad-footprints/-/merge_requests/3331, footprint `LED_SK6812MINI-E_PLCC4_3.2x2.8mm_P1.5mm`. Its author says the Edge.Cuts were compared with Adafruit's NeoKey breakout PCB, and that the LED is mounted facing the bottom. It uses four pads **1.6 x 0.82** at x = +/-2.6, y = +/-0.75 (pad pitch 1.5, pads from x = 1.8 to 3.4) and a board cut-out of **3.6 x 3.2** (x +/-1.8, y +/-1.6) with **0.2** corner radius, i.e. 0.2 mm clearance around the 3.2 x 2.8 body. Pin 1 is at (+2.6, -0.75) in that footprint's frame (mirrored from the datasheet top view, since it looks at the board from the other side).
- **Differences to resolve when building our footprint:** (a) the datasheet pad is 1.8 long starting at the body edge; the community pad is 1.6 long starting 0.2 further out. (b) The cut-out is a design choice (body + 0.2 clearance), not a datasheet number.
- **Resolved 2026-12-05 (built in `hardware/libs/`)**: cut-out 3.6 x 3.2 r0.2 as in the community footprint; pads 1.3 x 0.82 centered at x = +/-2.75 (copper from 2.1 to 3.4), i.e. 0.3 mm of copper-to-cut-out clearance instead of 0. The lead (body edge 1.6 plus 1.34, so to x = 2.94) still overlaps the pad by 0.84 mm. The 0.3 mm is a design choice, and the fab minimum is unverified.
- **Fab check, partly done 2026-12-05:** JLCPCB's capabilities page (https://jlcpcb.com/capabilities/pcb-capabilities, "Outline" table) states copper clearance from routed edges and routed slots >= 0.2 mm, so the 0.3 mm pad-to-cut-out clearance is within the fab limit and the board DRC minimum is set to 0.3. The page does **not** state a minimum inner corner radius for routed cut-outs, so the corner point below is still open.
- **Fab check, unverified (my general knowledge, not from a datasheet):** a board house mills the cut-out with a round bit, so inner corners are rounded to the bit radius, typically larger than 0.2. A 0.4 radius corner would reach about 0.12 mm into the body corner of this 0.2 clearance. Check the fab's minimum cut-out corner radius and consider corner reliefs before ordering.
- **Adafruit cross-check (read 2026-12-06)**: `adafruit/Adafruit-NeoKey-Breakout-PCB` (Eagle files, CC BY-SA, https://github.com/adafruit/Adafruit-NeoKey-Breakout-PCB), the single-key MX board with a Kailh socket and one reverse-mount SK6812MINI-E. Not copied into this repo, only read. Its package `NEO3535_REVERSE` has pads 1-VDD, 2-DOUT, 3-GND, 4-DIN, **1.2 x 0.9 at x = +/-2.65, y = +/-0.75** (so copper starts 0.25 mm from the cut-out), and a **3.6 x 3.2 milling outline with sharp corners** (no radius in the file). The LED and the Kailh socket are on the same side of that board. After undoing Adafruit's mirrored placement (checked against its trace endpoints), the pads seen from the **front, through the board**, are **VDD top-left, DIN top-right, GND bottom-right, DOUT bottom-left**, and this project's footprint on B.Cu gives the same chirality (1, 4, 3, 2 clockwise). So the pad numbering is not mirrored relative to a working product. This agrees with the 3.6 x 3.2 cut-out size and the community pad pitch, but **not** with the 0.2 mm corner radius, which comes only from the merge request. The README text on that repo says the pixel points "up through the spot where many switches would have an LED", which supports the reverse mount but is not a datasheet statement.
- **Still unverified**: the datasheet does not say which face emits light, and the "faces the bottom" statement comes from the merge request author. Confirm with a part in hand.

## Seeed XIAO RP2040 (module on header sockets)

Source: Seeed's official KiCad library, `XIAO-RP2040-DIP.kicad_mod` (copy in `datasheets/reference/`, CC BY-SA 4.0, see the README there). These numbers are read from a footprint file, not from a datasheet drawing, so they are good but a step below a drawing. Read on 2026-12-05.

- Two rows of **7 through-hole pads**, **2.54** pitch, rows **15.24** apart (matches the value the render guessed). Pads 1.524 round, drill 0.889.
- Pad coordinates (mm, footprint origin at the module center): pins 1 to 7 at x = +7.62, +5.08, ... -7.62 on the y = -7.62 row; pins 8 to 14 at x = -7.62 ... +7.62 on the y = +7.62 row. Pin 1 is therefore at (+7.62, -7.62), next to the USB-C end (+x side).
- Module outline about **21 x 17.8** (silkscreen x -10.41 to +10.54, y +/-8.89; courtyard 20.98 x 17.8). The USB-C connector sticks out about 1.4 mm past the +x end of the body.
- **Pin numbering checked 2026-12-05** against the front-view image in `datasheets/xiao-rp2040-pinout-sheet.xlsx` (the cells give D-pin to GPIO only; the physical order is in the image). Rotating the front view so USB-C points to +x (a rotation, not a mirror) gives: pads 1 to 7 = D0 to D6, pad 8 = D7, 9 = D8, 10 = D9, 11 = D10, 12 = 3V3, 13 = GND, 14 = 5V. That is also the order of the header rows in `datasheets/xiao-rp2040-schematic-v1.3.pdf` (J4 pin 7 = 5V, see `spec.md` Power notes), which was not re-read pad by pad. Pad coordinates are enforced by `scripts/check_footprints.py`.

## Cherry MX switch

Source: `datasheets/cherry-mx-catalog-2018-archive.pdf`, page 1 ("Keymodule MX", Cherry's catalog pages 62 and 63, the Internet Archive snapshot of 2018-07-15 of cherryamericas.com/wp-content/uploads/2014/12/mx_cat.pdf; Cherry's own site no longer serves it). A Farnell datasheet for the MX1A-Gxxx was tried first and had no PCB drawing, so it was dropped. Read on 2026-12-05.

- Hole diameters (drilling pattern, with fixing pins): **center hole 4 +0.1**, **fixing pin holes 1.7 -0.05** (the two plastic pegs), **contact pin holes 1.5 +/-0.05**. A smaller 1.0 +0.1 hole is for the LED/diode variants and is not used here.
- Hole positions are on a **1.27 mm grid** and I counted them from the drawing at 500 dpi (no printed coordinates). Relative to the center hole: the two pegs at **+/-5.08** along the center line; contact pin A at **(-3.81, +2.54)** and contact pin B at **(+2.54, +5.08)** (positive = toward the top of the drawing). Counting error is under half a grid cell. This agrees with the stock `Button_Switch_Keyboard:SW_Cherry_MX_1.00u_PCB` pad data (the checks below use it). Note that the stock footprint has its origin at pad 1, not at the key center (its 4 mm center hole is at (-2.54, 5.08) from pad 1), and its pad numbers are the other way round from marbastlib: compare contact positions as a set. The two contacts of a switch are interchangeable.
- Plate cutout **14 +/-0.05** square, plate thickness **1.5 +/-0.1**. Keymodule body about **15.6** square, key standard lead spacing 19.05.
- **Plate height (read 2026-12-05 at 600 dpi, side view "View of Keymodule")**: the **5** dimension runs from the switch's PCB seat up to the underside of the housing flange, which rests on the top face of the plate. So the plate's top face is **5 mm above the PCB's top face**, and with the 1.5 mm plate its bottom face is **3.5 mm** above it (the standoff length between PCB and plate). The pins stick out 3.3 below the seat, the total height is 11.6, and 3.6 of the stem shows above the housing.
- **LED position under the key**: the Cherry drawing ("with fixing pins and LED", not used for the switch itself) puts two small 1.0 holes about **4 grid cells = 5.08 mm** from the center hole, on the side **opposite the contact pins**. That reading is only good to about half a grid cell (0.6 mm). Adafruit's shipping NeoKey Breakout (see the SK6812MINI-E section) puts the LED cut-out center at **x = 0 and 4.699 mm** from the key center, on the same side. **Use 4.7 mm, x = 0**: in this file's frame (y down, contacts at negative y) that is **y = +4.7**. The Kailh socket sits on the contact side, and Adafruit's board has the socket and LED together, so they do not collide there. Check the 14.5 x 5.9 mm socket body against the cut-out in KiCad's 3D viewer before routing, because this file does not state the socket body's offset.

## MX socket and switch holes, comparison

With the Kailh socket holes (6.35 apart horizontally, 2.54 vertically) the contact pins land at the same positions as the MX contact pins. That is consistent: 2.54 + 3.81 = 6.35 horizontally and 5.08 - 2.54 = 2.54 vertically.

## Stock KiCad 9.0.9 libraries (checked 2026-12-04)

What `/usr/share/kicad/` already provides, and what has to be made in `hardware/libs/` (`CLAUDE.md` rule 6).

| Part | Symbol | Footprint |
|------|--------|-----------|
| XIAO RP2040 | **missing**, make it from `datasheets/xiao-rp2040-pinout-sheet.xlsx` | **missing**, make it, dimensions in the Seeed XIAO section above |
| Kailh MX hot-swap socket | `Switch:SW_Push` or similar (generic) | **missing**, make it (`Button_Switch_Keyboard.pretty` has no hot-swap footprint) |
| SK6812MINI-E | **do not use `LED:SK6812MINI`**: its pin numbers are 1 DOUT, 2 VSS, 3 DIN, 4 VDD, which differ from the MINI-E (1 VDD, 2 DOUT, 3 GND, 4 DIN). Make a project-local symbol. | **missing**: `LED_SK6812MINI_PLCC4_3.5x3.5mm` is the plain MINI, a different package. Make it. |
| 74AHCT1G125 | `74xGxx:74AHCT1G125` (pins 1 ~OE, 2 A, 3 GND, 4 Y, 5 VCC, matching TI). Confirm the pins again when placing it. | `Package_TO_SOT_SMD:SOT-23-5` |
| Alps EC11E with switch | generic `Device:RotaryEncoder_Switch` | `Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm`. Checked: A/C/B 2.5 pitch, S1/S2 5 apart and centered on C, rows 14.5 apart, tabs 7.5 from the A/C/B row, all **OK**. Mismatch: tab slot **centers are 11.2 apart vs 11.0 in Drawing No. 3**, so each slot sits 0.1 mm too far out (outer edges 12.7 vs 12.5). The stock footprint was drawn from a different Alps part (EC11E15204A3). **Decided 2026-12-05: make a project-local copy with 11.0 in `hardware/libs/`**, noting the stock footprint as its starting point. |
| 1N4148W | `Diode:1N4148W` (pin order to be checked against the datasheet) | `Diode_SMD:D_SOD-123` |

## Not covered by these datasheets

- **SOT-23-5** and **SOD-123** land patterns: use the stock KiCad footprints. TI's DBV land pattern is in `datasheets/74ahct1g125-ti.pdf` if a cross-check is wanted.
