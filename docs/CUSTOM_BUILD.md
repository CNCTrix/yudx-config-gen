# Build a custom printer for the YUDX changer

This page is for a printer you design and build yourself. The generator writes
the Klipper machine config. You build the frame and fit the changer.

## What you supply

- The frame, the rails, the gantry, the bed and the electronics bay. That is
  your design, not the generator's.
- The changer mechanical parts: the CAD, the CNC parts, the STL files, the bill
  of materials and the assembly instruction PDF from
  [`dumplinglab/YUDX-tool-changer`](https://github.com/dumplinglab/YUDX-tool-changer).
  Read the [assembly instruction](https://github.com/dumplinglab/YUDX-tool-changer/blob/main/YUDX%20Assembly%20Instruction.pdf)
  before you cut anything.
- The changer parts as one ready-to-assemble, all-inclusive kit, or as a
  self-build from that bill of materials. The package's
  [Start here page](https://github.com/CNCTrix/yudx-klipper/blob/main/docs/getting-started.md)
  lists both.

The upstream repository is mechanical only. It has no wiring and no electrical
data. The electrical side is this project's work, and no page claims it has run
on a machine.

## The size rule

The changer is an eight-hotend design. Eight docks sit 40 mm apart, so the row
spans `(8 - 1) * 40 = 280` mm of X travel. A wider frame does not add a ninth
dock: the design is eight.

The docks bolt to the frame, so the frame sets the row. The generator warns
when the build width is below 280 mm. Check the row against your own frame
before you order rails.

No printer brand is required. Any CoreXY frame with the travel, the height and
the room for eight docks works. The records in `data/machines.json` are
starting points, not a supported list.

## What the generator asks you

Answer **My own build**, then give:

- the frame shape: flying gantry with a fixed bed, or fixed gantry with a
  rising bed;
- the bed size and, in Advanced mode, the real X/Y/Z travel;
- the XY drive (AB or AWD) and the Z-motor count (2, 3 or 4);
- the mainboard, its variant and the firmware option;
- the X, Y and Z motors, or their rated current;
- how X and Y home: endstops or motor stall.

In Advanced mode you can also enter the frame opening, the rail travel, the
gantry cut lengths, the clearance around the carriage and the space for chamber
equipment. The generator then writes `FRAME_FIT.md`: a measured check, not a cut
list.

The toolhead, the probe and the fans are not asked. The package owns them.

## What the generator writes

- `printer.cfg`: the machine side, plus `[include toolchanger/*.cfg]`.
- `FIRMWARE.md`, `VERIFY.md` and `WIRING_AND_BOM.md`: the mainboard, the
  checks to run and the machine-side wiring and parts.
- `manifest.json`: every answer, so you can rebuild the bundle.

## What the package writes

[`CNCTrix/yudx-klipper`](https://github.com/CNCTrix/yudx-klipper) writes the
rear heater boards, the carriage board, the eight hotends, the dock fans, the
probe and the `T0`..`T7` macros. Copy its `toolchanger/` folder next to
`printer.cfg`. Set its own choices with its `configure.py`.

## What still needs measuring

Nothing here has run on a machine. Check these on your build:

- every pin against the silkscreen of the board you fitted;
- the dock positions and the clearance to each dock;
- the probe trigger height and its offsets;
- the thermistors, the heater power and the fuses;
- the MCU serial or CAN UUID of each board.

Start with the package's [Start here page](https://github.com/CNCTrix/yudx-klipper/blob/main/docs/getting-started.md)
for the build order, then [`HOST_SETUP.md`](HOST_SETUP.md) for the host,
firmware and first start.
