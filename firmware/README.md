# Firmware (QMK)

`macropad/` is a QMK keyboard definition (data-driven `keyboard.json`) generated from `docs/pinmap.md`.
It uses GPIO names (`GP26`, ...), not the XIAO D-pin names. Checked against the pin map by `scripts/check_pinmap.py`.

## Build

QMK CLI 1.2.0 is installed in `~/.local/share/qmk-venv` (symlinked to `~/.local/bin/qmk`), the firmware tree is `~/qmk_firmware` (shallow clone), and `~/qmk_firmware/keyboards/macropad` is a symlink to this folder.

1. One step needs sudo: `sudo apt install gcc-arm-none-eabi binutils-arm-none-eabi libnewlib-arm-none-eabi`
2. `qmk compile -kb macropad -km default`
3. Flash the `.uf2` by holding the XIAO's B (boot) button while plugging it in, then copy it to the drive that appears.

## Status / unverified

- **Compiles** (2026-12-05, `arm-none-eabi-gcc` 13.2.1, QMK CLI 1.2.0): `qmk compile -kb macropad -km default` produces `macropad_default.uf2` (74 KB). **Never flashed or tested on hardware.** `qmk lint -kb macropad` passes (2026-12-05), so `keyboard.json` is valid against QMK's schema. The schema was read from docs.qmk.fm on 2026-12-05 (reference_info_json, encoders, rgb_matrix, drivers/ws2812, platformdev_rp2040).
- `"bootloader": "rp2040"` is accepted by the schema (`qmk info` shows it), but a successful compile and flash still has to confirm it.
- `"maintainer": "TODO"` and `"url": "https://example.com/TODO-macropad"` are placeholders (the schema requires both, and a non-empty url).
- `usb` vid/pid are placeholder test values (0xFEED / 0x4D50), not allocated ones.
- Encoder `"resolution": 2` is derived, not read: the EC11E15244B2 has 30 detents and 15 pulses, so two detents per pulse. Check by turning it. If direction is reversed, swap `pin_a`/`pin_b`.
- **RGB matrix order is provisional**: LED n is mapped to key n (row by row). The real chain order is a layout decision (`docs/spec.md` open decisions) and this list must be reordered to follow it. `max_brightness` 100 is a placeholder cap for USB power (`docs/spec.md` Power notes), not a measured value.
- The encoder button is matrix position [0,3]; the keymap sends mute, rotation sends volume.
- **Board profile risk (unverified):** QMK has no XIAO RP2040 profile, so this builds with the generic RP2040 board (Pro Micro-style). The pico-sdk's own XIAO header (`lib/pico-sdk/src/boards/include/boards/seeed_xiao_rp2040.h`) says 2 MB flash, W25Q080 second-stage bootloader, and `PICO_XOSC_STARTUP_DELAY_MULTIPLIER 64` ("on some samples the xosc can take longer to stabilize"). I did not confirm that QMK's generic profile matches these. If the board does not enumerate after flashing, look here first.
