# Reference files

Third-party files kept only to read dimensions from. Our own footprints are built in `hardware/libs/`.

| File | Source | License | Downloaded |
|------|--------|---------|------------|
| `XIAO-RP2040-DIP.kicad_mod` | https://github.com/Seeed-Studio/OPL_Kicad_Library, folder `Seeed Studio XIAO Series Library` | CC BY-SA 4.0 (per the repository's license) | 2026-12-05 |
| `XIAO-RP2040-SMD.kicad_mod` | same | same | 2026-12-05 |
| `SW_MX_HS_CPG151101S11_1u.kicad_mod` | https://github.com/ebastler/marbastlib, `footprints/marbastlib-mx.pretty/` | CERN-OHL-P-2.0 | 2026-12-05 |

If a footprint in `hardware/libs/` is derived from one of these, say so in its description and keep that file's license and attribution (CC BY-SA 4.0 for the Seeed files means share-alike applies to the derived footprint; CERN-OHL-P-2.0 for marbastlib is permissive but needs the notice kept).

## Derived footprints (built in `hardware/libs/`, see `hardware/libs/README.md`)

- `XIAO-RP2040-DIP.kicad_mod` -> `XIAO_RP2040_DIP_THT` (CC BY-SA 4.0, SMD pads and 3D model references removed).
- `SW_MX_HS_CPG151101S11_1u.kicad_mod` -> `SW_MX_HotSwap_Kailh_CPG151101S11_1u` (CERN-OHL-P-2.0, renamed, 3D model reference removed).
- `XIAO-RP2040-SMD.kicad_mod` is not used.
