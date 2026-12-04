---
description: Regenerate the concept renders with Blender
argument-hint: "[preview|final] [view numbers, e.g. 14,02]"
---
Run the render script, for example:

`~/tools/blender/blender-4.5.17-linux-x64/blender --background --python mechanical/render/render_macropad.py -- output/renders $ARGUMENTS`

Use `preview` if no argument is given (final takes about 20 minutes, so run it in the background). Then look at the images and report anything broken (black artifacts, bad framing, noise). Remind the user that the renders are illustrative only and not built from the KiCad design (see `mechanical/render/README.md`).
