# Concept renders

`render_macropad.py` builds a simplified 3D model of the macropad in Blender and renders 16 views (bare PCB, populated PCB top and bottom, each individual part, plate, case, exploded view, assembled views).

**These renders are illustrative only.** They are built from the spec and from dimensions read off the datasheets, not from the KiCad design. They also still show an older concept (encoder top right, XIAO mid-board, 7 degree wedge case) that differs from the recorded decisions in `docs/spec.md`. Do not take measurements from them, and do not use them for manufacturing.

## Run

Blender 4.5 LTS is used, installed outside the repo (portable tarball, no admin rights needed):

```bash
~/tools/blender/blender-4.5.17-linux-x64/blender --background \
  --python mechanical/render/render_macropad.py -- output/renders final
```

Arguments after `--`: output folder, `preview` (720x450, 24 samples, about 100 s for all views) or `final` (1500x938, 80 samples, about 20 min), and an optional comma-separated list of view numbers or names, for example `14,02`.

Output goes to `output/renders/`, which is gitignored. Rendering is CPU-only (Cycles).

## Open the model in Blender

The PNGs are flat images. To explore the 3D model itself, save it as a `.blend` file (no rendering, takes a few seconds) and open that:

```bash
~/tools/blender/blender-4.5.17-linux-x64/blender --background \
  --python mechanical/render/render_macropad.py -- output blend
~/tools/blender/blender-4.5.17-linux-x64/blender output/macropad_concept.blend
```

The file is in the assembled pose with lights and a camera, and render settings are 1500x938 at 80 samples (Cycles, CPU). Parts are grouped under a `stack` object (`G_pcb`, `G_plate`, `G_caps`, ...) and the case is a separate object, so hiding groups in the Outliner works. Press F12 to render. The file is gitignored with the rest of `output/`.

## What comes from datasheets, and what is a guess

Read from datasheets (see `docs/footprints.md`):
- Key pitch 19.05 mm, MX pin positions, 14 x 14 mm plate cutouts.
- Alps EC11E mounting pattern (Drawing No. 3): pin rows 14.5 mm apart, tabs 12.5 mm apart.
- Kailh socket pad size and spacing (2.55 x 2.5 mm pads, 6.35 x 2.54 mm hole spacing).
- SK6812MINI-E package size 3.2 x 2.8 x 1.78 mm.
- XIAO RP2040 outline 21 x 17.8 mm (Seeed product page).

**Guessed or unverified (illustrative only):**
- XIAO board thickness (1.2 mm), header height (2.5 mm), pin-row spacing (15.24 mm), USB-C size (8.94 x 7.3 x 3.2 mm), shield and label sizes.
- Encoder can size (12 x 13.4 mm) and shaft length; knob diameter (18 mm) and height.
- Hot-swap socket shape (two plain blocks instead of the real L-shaped body).
- LED placement: the LEDs sit in the gaps between keys. Where the real SK6812MINI-E goes is not decided.
- Case: 7 degree wedge, 3 mm walls, 0.3 mm clearance, USB cutout, the notch in the plate around the XIAO. No mounting holes, screws or feet, because the board outline and mounting holes are still open decisions.
- Switch and keycap shapes, heights and colors.
