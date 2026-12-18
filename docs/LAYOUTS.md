# The hardware layouts, and where each one is written down

The YUDX changer brings its own hardware files. This generator writes the
machine side, so it has to know which of the package's layouts you build. Every
answer below has one page in `CNCTrix/yudx-klipper` that says how to build it,
with the pins, the fuses and the install steps.

The form asks these questions in step 1 under **Changer hardware**, and shows
the link under each answer. The command line takes the same three answers.

Every heater board is on USB. The Mellow Fly Tool-Lite CAN is the only CAN
device, so CAN appears once: on the moving carriage.

## 1. What heats the eight hotends (`--heater-board`)

| Answer | What it is | Boards to flash | Read |
|---|---|---|---|
| `hydra` (default) | one Pulsar3D Hydra (USB): 8 heaters, 8 thermistors, 8 dock fans and 8 LEDs on one board | one | [One Pulsar3D Hydra](https://github.com/CNCTrix/yudx-klipper/blob/main/board-sets/pulsar3d-hydra/README.md) |
| `micro4` | four Mellow Fly Micro 4 boards (USB), two hotends each, 7.5 A or 10 A heater fuse per board, 24 V dock fans | four, on one USB hub | [4 × Micro 4](https://github.com/CNCTrix/yudx-klipper/blob/main/board-sets/mellow-micro4-x4/README.md) |
| `own` | your own heater outputs: any board or boards with eight heater outputs and eight thermistor inputs | yours | [MCU options](https://github.com/CNCTrix/yudx-klipper/blob/main/mcu/README.md) |

## 2. What sits on the carriage (`--carriage`)

| Answer | What it is | Read |
|---|---|---|
| `tool-lite` (default) | a Mellow Fly Tool-Lite CAN on the carriage, on CAN through the umbilical. The board the shipped pins are written for | [The pin map](https://github.com/CNCTrix/yudx-klipper/blob/main/wiring/README.md#the-toolhead-board-fly-tool-lite-or-none) |
| `direct` | no board: the extruder stepper, both fans and the probe run to the printer mainboard. This is the stock YUDX wiring | [Direct wiring example](https://github.com/CNCTrix/yudx-klipper/blob/main/mcu/direct.cfg.example) |

## 3. Where the CAN bus comes from (`--can-source`)

Used only with the Tool-Lite carriage board; it is the only CAN device.

| Answer | What it is | Read |
|---|---|---|
| `mainboard` (default) | the motion mainboard's own CAN port, if it has one | [MCU options](https://github.com/CNCTrix/yudx-klipper/blob/main/mcu/README.md) |
| `utoc` | a Mellow FLY-UTOC-1: USB to CAN, and it feeds 24 V to the carriage board | [Wiring](https://github.com/CNCTrix/yudx-klipper/blob/main/wiring/README.md) |
| `u2c` | a BTT U2C: USB to CAN, no power distribution, so power each board locally | [Wiring](https://github.com/CNCTrix/yudx-klipper/blob/main/wiring/README.md) |

## What the answer changes here

Nothing in `printer.cfg`, `FIRMWARE.md`, `VERIFY.md` or `WIRING_AND_BOM.md`.
This generator does not write the changer hardware. The answer is recorded in
`printer.cfg` as three comment lines above the include, in `manifest.json`, and
in the summary the generator prints, so the bundle says which page you follow.

`configure.py` in the package writes the Hydra or Micro 4 layout, with direct
wiring or a Tool-Lite. Copy the package's `toolchanger/` folder and follow the
page above.

## The host

The host is not one of these answers: any Linux computer that runs Klipper and
Moonraker works, with one free USB port, plus a CAN port or one USB-to-CAN
adapter. [Host setup](HOST_SETUP.md) has the order of work.
