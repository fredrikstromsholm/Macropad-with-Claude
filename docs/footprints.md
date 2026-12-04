# Footprint dimensions (read from datasheets)

Values below were read from the drawings on 2026-12-04. Everything is in mm. Use these to check a footprint, not to replace one. Per `CLAUDE.md` rule 6, new footprints go in `hardware/libs/` with their source noted.

## Alps EC11E15244B2 (encoder with push switch)

Source: `datasheets/alps-ec11e-catalog.pdf`, page 2, **Drawing No. 3** (this part is listed under drawing 3 in the product list). Viewed from the mounting side.

- Encoder pins **A, C, B**: one row of three, 2.5 apart (A to B is 5), C in the middle.
- Push switch pins **D, E**: one row of two, 5 apart, centered over C.
- Distance between the A/C/B row and the D/E row: 7.5 + 7 = **14.5** (via the centerline of the mounting tabs).
- Two mounting tabs on the centerline, **12.5 +/- 0.05** apart, slots about **1.5 x 2.6** (tolerance +0.1/0).
- Pin holes: 5 holes, **diameter 1.0 (+0.1/0)**. General tolerance +/- 0.1.
- Shaft: diameter 6, 20 long (flat), body height 7.5 max, push travel 1.5.
- Switch symbol: D to E closes when pushed. Which of A and B is which channel is not stated on the drawing, so check this in firmware or by testing.

## Kailh CPG151101S11-1 (MX hot-swap socket)

Source: `datasheets/kailh-cpg151101s11-1-spec.pdf`, page 1 (part drawing) and page 9 (recommended PCB layout; page 9 says single-face board, T = 1.6). Tolerance +/- 0.05.

- Two solder pads, each **2.55 x 2.5**.
- Two round holes, **diameter 3.00**, centers **6.35** apart horizontally and **2.54** vertically. This matches the MX pin positions.
- Pad position relative to each hole is only given as the 2.55 pad width. The exact offset is not dimensioned, so take it from a known-good community footprint and check against this list.
- Body about 14.5 x 5.9 x 3.05. Locating pegs diameter 2.90 +/- 0.05.

## Not covered by these datasheets

- The **MX switch** itself (central 4 mm hole, 1.5 mm pin holes, 14 mm plate cutout). Source this when choosing the switch.
- **SOT-23-5**, **SOD-123** and **SK6812MINI-E** footprints. The SK6812 drawing is in `datasheets/sk6812mini-e-rev04-akizuki.pdf` and has not been read yet.
