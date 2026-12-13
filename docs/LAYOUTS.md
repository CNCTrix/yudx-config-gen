# The hardware layouts, and where each one is written down

The YUDX changer brings its own hardware files. This generator writes the
machine side, so it has to know which of the package's layouts you build. Every
answer below has one page in `CNCTrix/yudx-klipper` that says how to build it,
with the pins, the fuses and the install steps.

The form asks these questions in step 1 under **Changer hardware**, and shows
the link under each answer. The command line takes the same three answers.

## 1. What heats the eight hotends (`--heater-board`)

| Answer | What it is | Boards to flash | Read |
|---|---|---|---|
| `hydra` (default) | one Pulsar3D Hydra: 8 heaters, 8 thermistors, 8 dock fans and 8 LEDs on one board, on CAN or USB | one | [Wiring](https://github.com/CNCTrix/yudx-klipper/blob/main/wiring/README.md) |
| `micro4` | four Mellow Fly Micro 4 boards, two hotends each, 5 A heater fuse per board, 24 V dock fans | four, or three plus a USB-to-CAN bridge | [4 × Micro 4](https://github.com/CNCTrix/yudx-klipper/blob/main/board-sets/mellow-micro4-x4/README.md) |
| `tool-lite-x9` | nine Mellow Fly Tool-Lite CAN boards, one per hotend, split by three FLY-CANBUS expanders | nine | [9 × Tool-Lite CAN](https://github.com/CNCTrix/yudx-klipper/blob/main/board-sets/mellow-tool-lite-x9/README.md) |
| `own` | your own heater outputs: any board or boards with eight heater outputs and eight thermistor inputs | yours | [MCU options](https://github.com/CNCTrix/yudx-klipper/blob/main/mcu/README.md) |

One difference to know before you choose: the Tool-Lite CAN has no addressable
LED output, so that layout keeps no dock LEDs on the rear boards. The other two
have one LED output per dock or per pair.

## 2. What sits on the carriage (`--carriage`)

| Answer | What it is | Read |
|---|---|---|
| `tool-lite` (default) | a Mellow Fly Tool-Lite CAN on the carriage, on CAN through the umbilical. The board the shipped pins are written for | [The pin map](https://github.com/CNCTrix/yudx-klipper/blob/main/wiring/README.md#the-toolhead-board-fly-tool-lite-or-none) |
| `direct` | no board: the extruder stepper, both fans and the probe run to the printer mainboard. This is the stock YUDX wiring | [Direct wiring example](https://github.com/CNCTrix/yudx-klipper/blob/main/mcu/direct.cfg.example) |

## 3. Where the CAN bus comes from (`--can-source`)

| Answer | What it is | Read |
|---|---|---|
| `mainboard` (default) | the motion mainboard's own CAN port, if it has one | [MCU options](https://github.com/CNCTrix/yudx-klipper/blob/main/mcu/README.md) |
| `utoc` | a Mellow FLY-UTOC-1: USB to CAN, and it feeds 24 V to the carriage board | [Wiring](https://github.com/CNCTrix/yudx-klipper/blob/main/wiring/README.md) |
| `u2c` | a BTT U2C: USB to CAN, no power distribution, so power each board locally | [Wiring](https://github.com/CNCTrix/yudx-klipper/blob/main/wiring/README.md) |
| `bridge` | one board on the USB-to-CAN bridge firmware, which becomes the host's adapter | [9 × Tool-Lite CAN](https://github.com/CNCTrix/yudx-klipper/blob/main/board-sets/mellow-tool-lite-x9/README.md) |

## What the answer changes here

Nothing in `printer.cfg`, `FIRMWARE.md`, `VERIFY.md` or `WIRING_AND_BOM.md`.
This generator does not write the changer hardware. The answer is recorded in
`printer.cfg` as four comment lines above the include, in `manifest.json`, and
in the summary the generator prints, so the bundle says which page you follow.

The package's own `configure.py` writes the Hydra layout only. For the other
three, copy the package's `toolchanger/` folder and follow the page above.

## The host

The host is not one of these answers: any Linux computer that runs Klipper and
Moonraker works, with one free USB port, plus a CAN port or one USB-to-CAN
adapter. [Host setup](HOST_SETUP.md) has the order of work.
