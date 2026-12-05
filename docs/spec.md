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
| 2026-12-04 | LEDs reverse-mounted: SK6812MINI-E on the PCB bottom, body through a cut-out in the board | The MINI-E package is built for this: in the side view the body extends 1.78 - 0.84 = 0.94 below the lead plane, and the recommended PCB layout draws a body-sized outline between the pads. That outline is not labelled as a cut-out and has no dimensions, and the datasheet does not say which face emits. 2026-12-05: an open KiCad library merge request for the same part (compared by its author with Adafruit's NeoKey PCB) uses a 3.6 x 3.2 mm cut-out with 0.2 radius corners and pads 1.6 x 0.82 at x = +/-2.6, see `footprints.md`. That supports the reverse-mount approach, but it is a community source, so which face emits light is still **unverified**: check it with a part in hand, and check the fab's minimum cut-out corner radius, before ordering boards. | `datasheets/sk6812mini-e-rev04-akizuki.pdf` page 4 (rev02 page 4 is identical), `footprints.md` |
| 2026-12-05 | Hot-swap sockets go on the bottom layer; LEDs also on the bottom | The Kailh CPG151101S11 socket pads are mirrored relative to the MX switch contacts, so the socket is placed on the back (marbastlib footprint, same part). The LEDs sit in cut-outs on the same side. Expect keys, encoder and XIAO on top, sockets, LEDs, diodes and the shifter on the bottom (diode and shifter side is open until layout). | `footprints.md` (Kailh cross-check) |
| 2026-12-05 | Board outline: rectangle of about 82 x 63 mm, 2 to 3 mm corner radii, 1.6 mm thick | Four key columns on the 19.05 mm pitch: the 3x3 keys in columns 1 to 3 and a 4th column for the XIAO (top, USB-C toward the rear edge) and the encoder (bottom). Key area is 76.2 x 57.15 mm plus about 3 mm border per side. The module is 17.8 mm wide, so it fits in a 19.05 mm column. Thickness follows the 1.6 mm in the Kailh recommended layout. Sizes are a starting point: the hand layout in KiCad decides the final numbers. Under 100 x 100 mm being the cheapest fab tier is from general knowledge, **unverified**. | `footprints.md` (XIAO, Kailh), `datasheets/kailh-cpg151101s11-1-spec.pdf` page 9 |
| 2026-12-05 | Mounting holes: 4x M2 in the corners, stock `MountingHole:MountingHole_2.2mm_M2` | M2 fits in the 3 mm border, where M3 heads or standoffs (about 5.5 mm) would not. Stock KiCad footprint, so no project-local copy (rule 6). An optional 5th hole in the middle of the key area is allowed if it clears the socket bodies and LED cut-outs, which is **not checked**. Hole positions are set in the layout. | `CLAUDE.md` rule 6 |
| 2026-12-05 | Case: FR4 sandwich, ordered with the PCB. Top plate (1.5 mm FR4, 14.0 mm switch cut-outs, large cut-out over the 4th column for the XIAO and encoder), standoffs, PCB, standoffs, bottom plate, rubber feet | Hot-swap sockets are not meant to carry key force, so a plate is needed. All three boards come from one fab order and need no printer. 14.0 mm cut-outs and 1.5 mm plate thickness are from the Cherry catalog. The XIAO on sockets is taller than the plate's height above the PCB, hence the cut-out. Hole pattern for the plates matches the 4x M2 holes. **Read from the Cherry drawing 2026-12-05 (`footprints.md`):** the plate's top face is 5 mm above the PCB's top face, so with the 1.5 mm plate the top standoffs are **3.5 mm**. **Unverified, from general knowledge:** 5 mm or longer bottom standoffs (the socket bodies are 3.05 mm high, from the Kailh spec); check them against the real parts before ordering. A printed tray case stays possible later, but the wedge in the renders is a placeholder only. | `footprints.md` (Cherry MX, Kailh), `datasheets/cherry-mx-catalog-2018-archive.pdf` |
| 2026-12-05 | Finish: lead-free HASL, green solder mask, 1.6 mm | The board is hand-soldered (SOD-123, SOT-23-5, sockets), which works fine on HASL. ENIG gives flatter pads but costs more and is not needed. Green is usually the cheapest and fastest at the fab (general knowledge, not checked against JLCPCB's current options). | `CLAUDE.md` rule 8 |
| 2026-12-04 | Level shifter package: SOT-23-5 (TI DBV) | Larger pins than SC-70, easier to hand-solder. | `datasheets/74ahct1g125-ti.pdf` page 1 |
| 2026-12-05 | LED reference designators: `LED1`..`LED9` | Clearer in the schematic and BOM, and keeps `D1`..`D10` for the matrix diodes. `LEDn` follows chain position n, and the key it sits under is set during layout. A custom prefix means the new symbol in `hardware/libs/` needs its reference set to `LED`. | `CLAUDE.md` conventions |
| 2026-12-05 | Encoder footprint: project-local copy with tab slot centers 11.0 apart | The stock KiCad footprint has them 11.2 apart (drawn from another Alps part). Built in `hardware/libs/` with the source noted (rule 6), checked against `footprints.md`. | `datasheets/alps-ec11e-catalog.pdf` page 2, Drawing No. 3 |
| 2026-12-05 | Net names are lowercase in `pinmap.md` | `row0`, `col0`, `enc_a`, `enc_sw`, `led_data` and so on, per the `CLAUDE.md` convention. QMK's own `COL2ROW` keyword stays uppercase. | `CLAUDE.md` |
| 2026-12-04 | LED chain passives, see "LED chain" below | Read from the datasheet application circuits. | `datasheets/sk6812mini-e-rev04-akizuki.pdf` section 16, `datasheets/74ahct1g125-ti.pdf` section 8.3 |
| 2026-12-05 | LED footprint pads pulled back 0.3 mm from the cut-out | The community geometry puts the pad edge exactly on the 3.6 x 3.2 cut-out (0 mm of copper to board edge). Pads are 1.3 x 0.82 at x = +/-2.75 instead; the lead still overlaps by 0.84 mm. The 0.3 is a choice, not a datasheet or fab number. | `footprints.md` (SK6812MINI-E), `hardware/libs/README.md` |
| 2026-12-05 | Board copper-to-edge DRC minimum set to 0.3 mm (KiCad default 0.5) | JLCPCB's published capabilities page (read 2026-12-05, 2-layer FR-4) gives copper clearance from routed board edges and routed slots as >= 0.2 mm. The LED pads sit 0.3 mm from their cut-out by design, which the 0.5 default flagged as 36 errors. 0.3 keeps 0.1 mm over the fab limit. The cut-out's minimum inner corner radius is **not** stated on those pages, so it is still unverified. | `https://jlcpcb.com/capabilities/pcb-capabilities` (Outline table), `hardware/macropad.kicad_pro` |
| 2026-12-05 | Passives are 0805 | Hand-soldered, widely stocked, 10 uF at 10 V or more is easy in 0805. Applies to R1 (470), C1 to C9 (100 nF), C10 (10 uF) and C11 (100 nF). For C10 choose an X5R or X7R part rated 16 V or more: a ceramic's capacitance drops with DC bias, and a 10 V part at 5 V can lose a large share of its 10 uF (general knowledge, not checked against a specific part's datasheet). | `CLAUDE.md` rule 7 |
| 2026-12-05 | XIAO footprint: through-hole pads only | The module sits on header sockets, so Seeed's SMD castellation pads are dropped. | `hardware/libs/README.md` |
| 2026-12-05 | Reference designators: encoder `SW10` with diode `D10`, shifter `U2`, series resistor `R1`, caps `C1`..`C9` (per LED), `C10` (bulk), `C11` (shifter) | Standard prefixes; SW1..SW9 are numbered row by row as in `pinmap.md`. | `pinmap.md` position map |
| 2026-12-05 | Schematic is generated by `scripts/gen_schematic.py`; the project symbol table lists the stock libraries | No global `sym-lib-table` on this machine, so ERC could not find `Device`, `power` etc. The generator refuses to overwrite a schematic that has symbols unless `--force`. | `scripts/gen_schematic.py`, `hardware/sym-lib-table` |

## Open decisions

- Bottom standoff height and the plate outlines: check against the real parts before ordering. The 3.5 mm top standoff is from the Cherry drawing. The concept renders in `mechanical/render/` still show a 7 degree wedge case, which is a placeholder and no longer the plan.
- Diode manufacturer (ratings differ between makers).
- LED chain order (row by row or serpentine). This is a layout and firmware choice, so decide it during layout. QMK's RGB matrix config must follow the chosen order.
- Footprints: built 2026-12-05 in `hardware/libs/` (XIAO, Kailh socket, SK6812MINI-E, EC11E), see `hardware/libs/README.md`. Still open there: LED light-emitting face, fab cut-out limits, see "Unverified" in that file.
- PCB: the 43 footprints are imported (2026-12-05), but there is no outline, placement or routing yet. It is laid out by hand in KiCad 9.0.9.

## LED chain (checked 2026-12-04)

SK6812MINI-E application circuit (rev04 section 16). The figure is reused from the plain SK6812MINI datasheet and uses **that** part's pin numbers (1 DIN, 2 VDD, 3 DOUT, 4 VSS). Ignore its numbers and use the MINI-E pinout from section 5: **1 VDD, 2 DOUT, 3 GND, 4 DIN**.

- **Decoupling capacitor at each LED**, VDD to GND. The text says the capacitor "between beads is essential". The value label in the figure is too blurry to read at the source resolution (an embedded 293 x 1307 px image). The same drawing in the SK6812MINI datasheet (BTF-Lighting copy) is just as blurry at 500% zoom, and a web search found no stated value. **Decision (2026-12-05): use 100 nF (0.1 uF) at each LED.** This is a design choice based on common practice for addressable LEDs, **not a datasheet value**.
- **Series resistor on the data line**: "about 500 ohms" for short distances between LEDs. The figure puts one between the controller and the first DIN, and one at the far end of the chain. On this board the LEDs are millimetres apart, so one resistor between the shifter output and LED1 DIN is the plan. **Decision (2026-12-05): 470 ohm**, a common E12 value that fits "about 500". Reference designator: `R1` (or the next free number).
- **Bulk capacitor near the first LED**: not mentioned in the SK6812MINI-E datasheet. **Decision (2026-12-05): add one 10 uF capacitor from 5V to GND near LED1.** It is a design choice from common practice, not a datasheet requirement. It absorbs the current steps when the LEDs switch, and the cost is one more BOM line. Pick a ceramic rated 10 V or more when the BOM is made.
- **74AHCT1G125 decoupling**: 0.1 uF from VCC to GND, as close to the pin as possible (TI section 8.3). TI says 0.1 uF in parallel with 1 uF is common.
- **74AHCT1G125 unused input**: ~OE must not float. Tie it to GND (enabled). TI section 5.3 note 1 also requires unused inputs to be held at VCC or GND.
- **Logic levels**: the shifter output is VOH >= 4.4 V at VCC = 4.5 V and -50 uA (TI section 5.5). That is well above the LED's VIH = 0.7 x VDD = 3.5 V at 5 V.

### VBUS margin for the 74AHCT1G125

- The shifter's recommended VCC is **4.5 to 5.5 V** (TI section 5.3). The SK6812MINI-E IC parameters are also specified at VDD = 4.5 to 5.5 V (rev04 section 10). Its absolute supply range of 3.7 to 5.5 V is in section 8.
- The XIAO 5V pin is wired straight to USB VBUS (see Power notes), so both parts see whatever VBUS is after the cable.
- USB 2.0 allows VBUS at the device to fall below 4.5 V on some port types. Low-power bus-powered hub ports may supply about 4.4 V. **That number is from general knowledge of the USB 2.0 spec, not from a datasheet in this repo, so it is unverified.**
- Conclusion: on a normal host port with a decent cable and capped LED brightness, VBUS stays near 5 V and the shifter is within spec. Below 4.5 V both parts are outside their recommended range, so the shifter is not the only weak point. At low VDD the LED's VIH also drops (0.7 x 4.4 = 3.08 V), and the 3.3 V GPIO would then clear it directly. A bypass footprint (a solder jumper or a 0 ohm resistor from `led_data` to `led_data_5v`) was considered as a fallback. **Decision (2026-12-05): no bypass.** The shifter stays in the data path with no jumper. Reasons: at a normal 5 V the 3.3 V GPIO does not meet the LED's 3.5 V VIH, so a bypass would only help in the narrow window where VBUS sags to roughly 4.7 V or below, and in that case the LEDs themselves are already out of their 4.5 to 5.5 V recommended range. It would also add a part and a routing detail for little gain. Revisit only if a built board misbehaves on weak USB ports.

## Power notes

- LEDs run from the XIAO 5 V pin (USB VBUS). Nine LEDs at full white may exceed what USB should supply. Cap brightness in QMK.
- SK6812MINI-E absolute supply range is 3.7 to 5.5 V (recommended 4.5 to 5.5 V, see LED chain); the datasheet lists a 12 mA version, roughly 36 mA per LED at full white (about 324 mA for nine). Unverified estimate, check against the datasheet before sizing power.
- VERIFIED (2026-12-04, XIAO RP2040 v1.3 schematic at high zoom, `datasheets/xiao-rp2040-schematic-v1.3.pdf`): the 5V header pin (J4 pin 7) is wired directly to the USB VBUS net. The only diode (D2, NRS0320MW2T1G) sits between VBUS and the 3.3 V regulator input, not in the path to the 5V pin. No fuse or current limiter is shown on this sheet, so the supply limit is whatever the USB host provides. The 3V3 pin is the RS3236-3.3 regulator output; its current limit was not checked and the 3V3 rail is not used.

## Out of scope for v1

OLED, wireless, bare RP2040 design, per-key rotary layers beyond QMK defaults.
