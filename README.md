# yudx-config-gen

Config generator for the YUDX 8-hotend tool changer: it writes the machine
side of a Klipper config and includes the changer package, so the docks, the
hotends, the probe and the tool macros are already in place.

You start from your own printer or from one prebuilt machine. You answer a few
questions about the frame, the size, the mainboard and the motors. You get a
bundle with `printer.cfg` and the reference pages you need to install and
verify it.

**This repository is derived.** It starts as a copy of
[`CNCTrix/corexy-klipper-config-gen`](https://github.com/CNCTrix/corexy-klipper-config-gen)
at `8699f0f`, with its history and its GPL-3.0 licence. That repository stays
the single-toolhead generator. This one is the changer generator.

> **Important:** the files are ready to install, but you still need a computer
> to copy them to the printer, flash firmware and calibrate. Never power motors
> or heaters until `VERIFY.md` is complete.

## Two ways to start

### My own build

Answer **Which printer are you starting from?** with **My own build**, then
describe the frame: the shape, the travel, the bed, the mainboard and the
motors. No printer brand is required. The only size rule is the dock row: the
eight docks sit 40 mm apart, so the frame needs at least 280 mm of X travel.

See [`docs/CUSTOM_BUILD.md`](docs/CUSTOM_BUILD.md) for what you supply and
what the generator writes.

### A prebuilt printer

Pick one record from `data/machines.json` and the generator starts from its
size. The records are CoreXY machines with enough X travel for the eight
docks. Voron 2.4 (350 mm) and Voron Trident (350 mm) also set the frame shape
and the Z-motor count. Every other record sets the bed size only, so you choose
the shape.

The records are starting points, not a supported list. Any CoreXY frame of the
right size works.

## What it supports

- Two frame shapes: flying gantry with a fixed bed (four Z motors, QGL), or a
  fixed gantry with a rising bed (two, three or four Z motors, Z tilt). Both
  offer AB or AWD XY motors.
- 250/300/350 mm bed presets or any custom size, and any custom build area.
- Eighteen mainboard families with their pin maps and firmware options.
- An optional measured frame check: clear opening, rail travel, gantry cut
  lengths, toolhead clearance and chamber equipment.
- The YUDX changer: eight hotends, the docks and the probe come from the
  package, and one line, `[include toolchanger/*.cfg]`, puts them in the config.
- Full details are in [`docs/FIELD_GUIDE.md`](docs/FIELD_GUIDE.md).

## The changer comes from another repository

This generator writes the machine side only. The changer hardware is
[`CNCTrix/yudx-klipper`](https://github.com/CNCTrix/yudx-klipper):

- the rear heater boards, all on USB: your own heater outputs, one Pulsar3D
  Hydra, or four Mellow Fly Micro 4 boards;
- the carriage: a Mellow Fly Tool-Lite CAN (the only CAN device), or the
  extruder wired direct with no board;
- eight hotends that share one extruder motor;
- the dock fans, the Omron D2F-01 probe and the `T0`..`T7` macros.

You choose those three on the command line (`--heater-board`, `--carriage`,
`--can-source`) or in the form's "Changer hardware" questions. The bundle does
not change with the answer; it records it in `printer.cfg` and `manifest.json`,
with the package page to follow. Every answer and its page are listed in
[The hardware layouts](docs/LAYOUTS.md).

Copy that repository's `toolchanger/` folder next to `printer.cfg`. The machine
side here matches it:

- `[stepper_z]` homes on `probe:z_virtual_endstop`, which the package's probe
  provides.
- No `PRINT_START` or `PRINT_END` is written, because the package defines them.
- No section is written twice, so Klipper loads both files.

The mechanical design is [`dumplinglab/YUDX-tool-changer`](https://github.com/dumplinglab/YUDX-tool-changer):
CAD, CNC parts, STL files, a bill of materials, the assembly instruction PDF
and RRF G-code. That repository is mechanical only. It has no wiring and no
electrical data. The electrical side is this project's work, and it has to be
measured on the real machine.

The parts come two ways: one ready-to-assemble, all-inclusive kit, or a
self-build from the upstream bill of materials. The package's
[Start here page](https://github.com/CNCTrix/yudx-klipper/blob/main/docs/getting-started.md)
lists both. No price is given here, because prices change by region and seller.

## The toolhead side is the package's

The toolhead questions of the source repository are not asked here, because the
package owns that hardware. The generator does not offer a toolhead electronics
board, a mechanical toolhead design, an extruder, a hotend, a fan, an LED chain
or a probe type. A command that names one stops with a message that says so.

That keeps one rule: each section is written once. Set the changer up with the
package's `configure.py`.

## What you get

Every bundle contains:

| File | Contents |
| --- | --- |
| `printer.cfg` | The machine side: `[mcu]`, `[printer]`, the X/Y/Z steppers and their TMC drivers, `[heater_bed]`, QGL or Z tilt, `[safe_z_home]`, `G32`, `PARK`, and `[include toolchanger/*.cfg]`. It writes no `[extruder]`, `[probe]` or `[fan]`: the package does |
| `FIRMWARE.md` | MCU, bootloader, clock and driver settings for the mainboard, the bed and build area, the pin-data sources and the board notes |
| `VERIFY.md` | On-printer commissioning checklist, including the leveling geometry, a `--from-manifest` rebuild command and the acceptance checks |
| `WIRING_AND_BOM.md` | Machine-side wiring and bill of materials: the bed heater and its supporting parts, the 24 V supply budget, the fuses and the mainboard connections. It does not describe the changer's own wiring; the package documents that |
| `FRAME_FIT.md` | Optional measured fit check, written only when you supply frame, toolhead or chamber equipment sizes. A planning check, not a cut list |
| `manifest.json` | Every selection, all warnings, and the values you still have to supply |

Copy `printer.cfg` and the package's `toolchanger/` folder into your Klipper
config directory. The other files are reference material.

## Using it from a phone vs a computer

| Task | Phone | Computer |
| --- | --- | --- |
| Read the README and docs | Yes | Yes |
| Generate a bundle with the Actions form | Yes | Yes |
| Download the bundle artifact | Yes | Yes |
| Run the Python CLI directly | Only through Codespaces | Yes |
| Edit `data/*.json` to add hardware | No | Yes |
| Run tests / `--matrix` | No | Yes |
| Copy `printer.cfg` to the Klipper host | No | Yes |
| Flash firmware and find serial/CAN IDs | No | Yes |
| Calibrate and verify on the printer | No | Yes |

### What you can do on a mobile device

- Open the repository in the GitHub iOS/Android app or a mobile browser and read
  all documentation and generated examples.
- Run the generator through **Actions → Generate Configuration Bundle → Run
  workflow**. The form exposes the printer, the bed size, the build area, the
  mainboard, its variant and firmware option, the motors and the X/Y and Z
  homing method. The simple Actions form still carries the source
  repository's toolhead fields; leave them empty, because a run that sets one
  stops with the message that the package owns that hardware.
- Download the finished bundle as a zip artifact to your phone's Files app.
- On the guided web form, tap the **?** beside any field for a short,
  plain-language explanation on the same page. A link leads to the full field
  guide if needed.
- Open a Codespace from the **Code** tab and type CLI commands in the browser.
  This works, but the editor is cramped on a phone — it is an emergency option,
  not the normal way to use it.

### What does **not** work on a mobile device

- Tapping a `.py` file in the repo does nothing; GitHub displays code but does
  not execute Python in the repository page. Use the guided web form instead.
- Editing `data/*.json` to add hardware is impractical on a phone.
- Copying the bundle into `~/printer_data/config/`, flashing MCU firmware,
  finding `/dev/serial/by-id/` or CAN UUIDs, and running calibration commands
  all need a terminal on the printer host. An SSH app on a tablet can do some of
  this, but it is awkward.

### Using a PC (the normal full workflow)

A computer does everything a phone can, plus the generation and installation
steps a phone cannot manage comfortably:

1. Open a terminal in the project folder (clone the repo first if needed).
2. List every option: `python generate.py --list`.
3. Generate a bundle. One example for a custom build and one for a prebuilt
   machine:

   ```powershell
   python generate.py --printer flying_gantry --bed 350 `
     --board mellow_flyboard_407zg --out out/my-build
   python generate.py --machine voron-24-350 `
     --board mellow_flyboard_407zg --out out/prebuilt
   ```

4. Review `printer.cfg`, `FIRMWARE.md`, `VERIFY.md`, `WIRING_AND_BOM.md` and
   `manifest.json`.
5. Copy `printer.cfg` and the package's `toolchanger/` folder into
   `~/printer_data/config/` on the Klipper host.
6. Build and flash Klipper firmware for the mainboard using `FIRMWARE.md`.
   The package's own page covers the changer boards.
7. Fill the remaining placeholders: the MCU serial or CAN UUID, the bed
   thermistor and, if it is a physical switch, the Z-endstop position.
8. Run `FIRMWARE_RESTART`, `STATUS` and the checks in `VERIFY.md`.
9. Calibrate the bed, the probe, PID, rotation distances and pressure advance
   as the package's pages describe, then set up your slicer.

You can also trigger the Actions form from a PC, but the local CLI is faster and
gives access to every option at once.

**In short:** generation is mobile-capable through the GitHub Actions form;
editing the generator, running its tests, installing the files and commissioning
the printer are computer work. See [Run it now](#run-it-now) for the direct
links.

## Platform support

| Platform | How to use it |
| --- | --- |
| Windows | Local CLI (`python generate.py ...`) with Python 3.10+, or either browser form |
| macOS | Local CLI, or either browser form |
| Linux desktop | Local CLI, or either browser form |
| Raspberry Pi / Raspberry Pi OS | Local CLI — pure Python, no compiled dependencies, works on ARM Linux |
| iPhone / iPad | Guided web form or GitHub Actions form in Safari/Chrome; no native Python CLI |
| Android phone/tablet | Guided web form or GitHub Actions form in Chrome; CLI possible with Termux but not required |
| Chromebook | Guided web form or GitHub Actions form in Chrome; Linux environment can also run the CLI |

The generator uses only the Python standard library and `pathlib`, so file paths
adapt to each operating system. The `/dev/serial/by-id/` strings you see in the
generated `printer.cfg` are Klipper values for the **printer's Linux host**, not
paths used by the generator itself.

Automated CI runs the Python suite and a smoke generation on **Ubuntu, Ubuntu
ARM, macOS and Windows** with Python 3.11 and 3.12, plus Python 3.10 on Linux,
via [`.github/workflows/test.yml`](.github/workflows/test.yml). Raspberry Pi
uses the same Linux/ARM code path. A Playwright workflow runs the browser form
under **Chromium desktop, iPhone/WebKit emulation and Android/Pixel emulation**.
The browser form needs a modern browser with JavaScript and WebAssembly
(current Safari, Chrome, Edge or Firefox).

The form installs a service worker: after one online visit that generates a
config (which downloads the Pyodide runtime), it opens and generates again with
no network. The cached copy is refreshed on the next online load.

## Automatic checks

Before anything is called ready, GitHub runs:

- **Spec audit** — asserts documented hardware facts (printer Z-motor counts,
  bed and Z geometry, CAN capability)
- **Python tests** — generation, homing, geometry, schemas, the machine catalog,
  the Klipper corpus and the web-form assets
- **Compatibility page drift check** — `tools/build_compat.py --check` fails when
  `docs/HARDWARE.md` falls behind `data/*.json`
- **Catalog schemas** — `tools/gen_schemas.py --check` fails when
  `schemas/*.schema.json` is stale, and the tests validate every catalog
- **Source link check** — `tools/check_sources.py` fetches every `sources[]` URL
  in `data/*.json` and fails on a dead link; it runs weekly (Mondays) and on
  demand via [`.github/workflows/source-links.yml`](.github/workflows/source-links.yml)
- **Klipper config parser and loader** — parses every `--matrix` bundle with
  Klipper's own `ConfigFileReader`, then loads every bundle and every mainboard
  through `klippy` in batch mode, so a requirement a syntax parse cannot see
  fails CI
- **Golden bundles** — the bundles in `tests/golden/` must stay byte-identical,
  so output cannot drift
- **Machine catalog** — `tools/import_catalog.py --check` fails when
  `data/machines.json` drifts from the catalog repository. It keeps only a
  CoreXY gantry with X travel for eight docks at 40 mm pitch
- **Browser tests** — the form served exactly like GitHub Pages, in desktop
  Chromium, iPhone/WebKit and Android/Pixel emulation
- **Cross-platform tests** — Ubuntu, Ubuntu ARM, macOS and Windows
- **Live smoke test** — checks every deployed file on the real Pages URL returns
  HTTP 200 after each deployment

These exist so a wrong spec or a missing published file fails automatically
instead of reaching a user.

## Why a generator

A Klipper config repeats a few numbers for every size and every board, and the
differences between board versions are easy to miss. This project turns that
data into selectable inputs and renders only the combination you choose,
including custom bed and build-area dimensions. Research and provenance are in
[`docs/RESEARCH.md`](docs/RESEARCH.md).

## Run it now

### On a phone — tap a link

These are real links that work on iOS and Android:

- **The guided setup form** — `https://cnctrix.github.io/yudx-config-gen/`. It is not published yet: this repository is private, and Pages has to be turned on first.
- **[Open the GitHub Actions generator](https://github.com/CNCTrix/yudx-config-gen/actions/workflows/generate.yml)** — tap **Run workflow**, choose your options, download the artifact.
- **[Open the advanced generator](https://github.com/CNCTrix/yudx-config-gen/actions/workflows/generate-advanced.yml)** — paste any full CLI options string.
- **[Open Codespaces](https://github.com/CNCTrix/yudx-config-gen/codespaces)** — browser terminal with Python ready.
- **[Field guide](https://github.com/CNCTrix/yudx-config-gen/blob/main/docs/FIELD_GUIDE.md)** — explanations of every option.
- **[Build a custom printer](https://github.com/CNCTrix/yudx-config-gen/blob/main/docs/CUSTOM_BUILD.md)** — what to build and what to measure.
- **[Host setup guide](https://github.com/CNCTrix/yudx-config-gen/blob/main/docs/HOST_SETUP.md)** — what to do with the files once downloaded.

### On a computer — terminal commands

```powershell
# See all options
python generate.py --list

# A custom build: flying gantry, 350 mm bed
python generate.py --printer flying_gantry --bed 350 `
  --board mellow_flyboard_407zg --out out/my-build

# A prebuilt machine: its record sets the size and, with a profile, the shape
python generate.py --machine voron-trident-350 `
  --board mellow_flyboard_407zg --out out/prebuilt

# A wide custom frame with a measured build area and leveling geometry
python generate.py --printer flying_gantry --bed 400 `
  --build-x 420 --build-y 400 --build-z 300 `
  --gantry-corners "-50,-10;470,440" `
  --level-points "60,30;60,330;360,330;360,30" `
  --board octopus_v1_1 --out out/wide

# XY stall homing, with real DIAG pins
python generate.py --printer moving_bed --bed 300 --z-motors 3 `
  --board octopus_v1_1 --xy-homing sensorless `
  --xy-diag-x ^PC1 --xy-diag-y ^PC2 --out out/stall

# Rebuild from the manifest the bundle holds
python generate.py --from-manifest out/my-build/manifest.json --out out/rebuild

# Every mainboard and geometry combination, and the test suite
python generate.py --matrix --out out/matrix
python -m unittest discover -s tests -t tests
```

Requires Python 3.10+. No third-party packages.

### Guided web form (GitHub Pages)

The [`docs/`](docs/) folder contains a phone-friendly step-by-step form. It
uses Pyodide to run the **same Python generator** in your browser — nothing is
uploaded, and custom bed and build-area values work. The first load downloads
the Pyodide runtime, so it needs an internet connection once.

The form walks through four steps: machine and size → mainboard → homing and
download → review. Step 1 asks which printer you are starting from, the frame,
the bed size, the motors and, in Advanced mode, the build area, frame fit and
measured leveling geometry. The toolhead and probe questions do not appear:
the package owns them, and the review shows the eight-hotend row. Every field
has a **?** button that shows a short explanation on the same page, with a link
to the full [`docs/FIELD_GUIDE.md`](docs/FIELD_GUIDE.md) if you want more
detail. The form never navigates away or loses your progress: the address bar
always holds a link to your current choices, so a refresh, a closed tab or a
link sent to someone else reopens the same configuration. Unknown or retired
options in an old link fall back to the defaults.

AWD is offered only when the chosen mainboard has four XY driver slots
(`x1`/`y1` in the pin data). On an eight-driver board the form says so and asks
for AB motors, because the second X and Y motors would take the extruder
sockets.

**Hosting:** GitHub Pages is configured from the `/docs` folder. Once Pages is
on for this repository, open `https://cnctrix.github.io/yudx-config-gen/`.
The same folder can also be hosted on any static host (Netlify, Cloudflare
Pages, Vercel, or a local `python -m http.server` for testing).

## How to use it

1. Run `python generate.py --list` to see the printers, the mainboards, the
   firmware options and the prebuilt machines.
2. Choose where you start: `--machine <id>` for a prebuilt record, or
   `--printer flying_gantry|moving_bed` with `--bed` for your own build.
   `--bed` accepts the 250/300/350 presets or any millimetre value;
   `--build-x/y/z` override the travel. A bed size other than 250/300/350
   derives the QGL or Z-tilt geometry from your dimensions.
3. Choose the frame drive with `--xy-drive ab|awd` and the Z-motor count with
   `--z-motors 2|3|4`.
4. Choose a mainboard, its variant and firmware option with `--board`,
   `--variant` and `--firmware`.
5. Choose the X, Y and Z motors with `--x-motor`, `--y-motor` and `--z-motor`,
   or pass the rated current from the motor label with `--x-rated-current`,
   `--y-rated-current` or `--z-rated-current`. The generator warns when a
   board's `run_current` is above the motor's rating; it never changes
   `run_current` itself.
6. Say how X and Y home: `--xy-homing endstop` (the default) or
   `--xy-homing sensorless` with `--xy-diag-x` and `--xy-diag-y`.
7. Generate the bundle with `--out <folder>`.
8. Rebuild later with `python generate.py --from-manifest out/<name>/manifest.json`.
   Add `--explain` to a rejected run to print a JSON `reason:` line naming the
   step and the values that did not fit. Add `--gantry-corners`, `--z-positions`
   or `--level-points` to bake measured leveling values into a rebuild.
9. Follow [`docs/HOST_SETUP.md`](docs/HOST_SETUP.md): install Klipper and a web
   UI, flash the mainboard, find the serial or CAN ID and copy the bundle into
   `~/printer_data/config/`. Copy the package's `toolchanger/` folder beside it.
10. Fill the placeholders listed at the top of `printer.cfg` and in
    `manifest.json`.
11. Run `FIRMWARE_RESTART` and `STATUS`, then work through `VERIFY.md` before
    homing or heating.
12. Calibrate, then set your slicer to call the package's `PRINT_START` and
    `PRINT_END`.
13. To support new hardware, edit the JSON files in `data/` and regenerate — see
    [`docs/DATA_MODEL.md`](docs/DATA_MODEL.md).

## Command-line options

| Group | Options |
| --- | --- |
| Machine | `--printer`, `--revision`, `--machine`, `--bed`, `--build-x`, `--build-y`, `--build-z`, `--gantry-corners`, `--z-positions`, `--level-points` |
| Motion | `--xy-drive`, `--z-motors`, `--z-rotation-distance`, `--z-gear-ratio`, `--max-velocity`, `--max-accel`, `--max-z-velocity`, `--max-z-accel`, `--square-corner-velocity` |
| Frame fit (optional) | `--frame-outer-x`, `--frame-outer-y`, `--frame-outer-z`, `--frame-inner-x`, `--frame-inner-y`, `--frame-inner-z`, `--rail-travel-x`, `--rail-travel-y`, `--gantry-x`, `--gantry-y`, `--toolhead-clearance`, `--toolhead-width`, `--toolhead-depth`, `--chamber-item`, `--extrusion-width`, `--frame-margin` |
| Motion motors | `--x-motor`, `--y-motor`, `--z-motor`, `--x-rated-current`, `--y-rated-current`, `--z-rated-current` |
| Mainboard | `--board`, `--variant`, `--firmware` |
| Homing | `--xy-homing endstop\|sensorless`, `--z-homing endstop\|probe`, `--xy-diag-x`, `--xy-diag-y`, `--z-endstop-x`, `--z-endstop-y` |
| Power and wiring | `--bed-power ac\|dc`, `--bed-watts`, `--hotend-watts`, `--psu-voltage 24\|48`, `--mains <id>`, `--bed-thermistor <id>`, `--xy-pulley 16\|20`, `--filament 1.75\|2.85`, `--enclosed`, `--chamber-temp`, `--xy-motor-mount chamber\|outside` |
| Output/testing | `--list`, `--out`, `--from-manifest`, `--matrix`, `--fail-on-errors`, `--strict`, `--explain`, `--version` |

`--toolhead-clearance` takes `name,left,right,front,back[,height]` in
millimetres, measured from the nozzle to each carriage edge with the fans,
probe and cable chain fitted; repeat it for each toolhead. `--chamber-item`
takes `name,wall,width,depth,height[,quantity]`, where wall is `left`, `right`,
`front`, `rear`, `floor`, `ceiling` or `external`; repeat it for a PTC heater,
filter, fan, CPAP blower or other equipment. Wall items add their protrusion to
the required opening, while external items are recorded but not counted inside
the chamber.

`--mains` names the wall supply the build will run on, so the AC bed parts and
the PSU note match it: `na_120_60` (default), `na_240_60`, `eu_230_50`,
`jp_100_50`, `jp_100_60`, `tw_110_60`, `kr_220_60`, `br_127_60` (see `--list`).
The bed wattage is taken as the heater's rating at that voltage.

`--enclosed` says the printer lives in an enclosure, and `--chamber-temp <°C>`
gives the chamber's peak air temperature (-20–100). The default
`--xy-motor-mount chamber` clears the warning when both X/Y motors publish an
ambient rating covering that temperature. A chamber-rated Class H motor that
publishes no ambient rating gets a documented 60 °C engineering allowance;
above 60 °C it warns, because insulation class alone is not an ambient rating.
`--xy-motor-mount outside` declares that the motors sit outside the heated
volume, so the chamber check does not apply: measure the air at the motors and
keep it within their rating. Supplies are always sized at the 80 % load rule.
`--list` prints the thermistor ids.

`--changer yudx` is the default. It is the only path, so you never have to pass
it. These flags are refused, because the package owns that hardware and a
command that names one stops with a message that says so: `--toolhead`,
`--toolhead-variant`, `--connection`, `--can-adapter`, `--toolhead-design`,
`--extruder`, `--hotend`, `--motor`, `--fans`, `--hotend-fan`, `--rgb`,
`--probe`, `--probe-pin`, `--probe-control-pin`, `--probe-x-offset`,
`--probe-y-offset`, `--no-starters` and `--bed-soak`.

## Mainboards and firmware

| Board | MCU / bootloader / clock | Confidence |
| --- | --- | --- |
| BigTreeTech Octopus V1.1 | STM32F446 / 32KiB / 12MHz, STM32F429 / 32KiB / 8MHz | verified |
| BigTreeTech Octopus Pro V1.0 | STM32F446 / 32KiB / 12MHz, STM32F429 / 32KiB / 8MHz, STM32H723 / 128KiB / 25MHz | verified |
| BigTreeTech Octopus Pro V1.1 | STM32H723 / 128KiB / 25MHz | verified |
| LDO Leviathan V1.2 | STM32F446 / 32KiB / 12MHz | verified |
| BigTreeTech Manta M8P V1.0 | STM32G0B1 / 8KiB / 8MHz | verified |
| BigTreeTech Manta M8P V1.1 | STM32G0B1 / 8KiB / 8MHz | verified |
| BigTreeTech Manta M8P V2.0 | STM32H723 / 8KiB / see board documentation | verified |
| BigTreeTech Kraken | STM32H723Z6 / 128KiB / 25MHz | verified |
| Fysetc Spider | STM32F446 / 32KiB / 12MHz | verified |
| BigTreeTech Octopus Max EZ | STM32H723 / 128KiB / 25MHz | verified |
| Makerbase (MKS) Monster8 V1.0 | STM32F407 / 48KiB / 8MHz | verified |
| Makerbase (MKS) Monster8 V2.0 | STM32F407 / 48KiB / 8MHz | verified |
| Mellow Super 8 HV | STM32F407 / 32KiB / 8MHz | verified |
| Mellow Fly-Super8 | STM32F407 / 32KiB / 8MHz | verified |
| Mellow Fly-Super8 Pro (H723) | STM32H723 / 128KiB / 25MHz | verified |
| Fysetc Spider v3.0 | STM32F446 / 32KiB / 12MHz | verified |
| FYSETC Spider King | STM32F407 / 32KiB / 8MHz | verified |
| Mellow Fly 9 (Flyboard FLY407ZG) | STM32F407 / 32KiB / 8MHz | verified |

## Frame shapes and XY drive

Step 1 has one dropdown covering every combination: flying gantry with AB
motors (two XY drivers, 4 Z) or AWD (four XY motors, 4 Z), and a fixed gantry
with a moving bed using 4, 3 or 2 Z motors, each in AB or AWD. The CLI
equivalents are `--xy-drive ab|awd` and `--z-motors 2|3|4`; the choice is
recorded in `manifest.json` as `xy_drive` and `z_motors`.

AWD renders `kinematics: generic_cartesian`, so it needs Klipper **v0.14.0 or
newer**, the first release with generic Cartesian kinematics. It also needs
four XY driver slots. The Mellow Fly 9 (Flyboard FLY407ZG) covers 4 XY + 4 Z
with nine drivers, and the Octopus Max EZ and FYSETC Spider King have ten. The
Octopus V1.1/Pro, Spider, Manta M8P and Kraken have eight sockets, so their
second X and Y motors would take the extruder sockets; on those boards choose
AB motors. Each `[carriage ...]` declares its `axis`, which Klipper's generic
kinematics requires.

## Bed leveling and homing

`flying_gantry` uses `QUAD_GANTRY_LEVEL` with four Z motors. `moving_bed` uses
`Z_TILT_ADJUST` with two, three or four Z motors. Preset beds keep their
measured tables; any custom bed or overridden build area derives the gantry
corners, Z positions and leveling points from the build dimensions. Measure the
result before leveling, or supply it directly with `--gantry-corners`,
`--z-positions` and `--level-points` (recorded in `manifest.json`).

Z homes on the package's probe through `probe:z_virtual_endstop`. A physical Z
endstop stays available with `--z-homing endstop`, and `--z-endstop-x` and
`--z-endstop-y` record a switch that is not under the bed centre.

`G32` homes X and Y, moves to the bed centre, homes Z, levels the bed
(`QUAD_GANTRY_LEVEL` or `Z_TILT_ADJUST`) and homes Z once more, so the leveling
offset is referenced to the probe or the switch. X and Y can home with physical
endstops (`--xy-homing endstop`, the default) or with TMC StallGuard
(`--xy-homing sensorless`). Sensorless mode writes the DIAG pins, the driver
threshold fields and a `HOME_SEQ` macro, and it warns until real pins are
supplied. Tune the thresholds with `SET_TMC_FIELD`; see
[Klipper's sensorless homing guide](https://www.klipper3d.org/TMC_Drivers.html#sensorless-homing).

## Compatibility checking

The generator validates every selection and reports warnings rather than
blocking the build:

- the eight-dock row against the build width: below 280 mm it warns;
- a build area larger or smaller than the bed (non-positive sizes are rejected);
- CAN capability, Z-motor count, driver variants and the derived pin data;
- a chamber temperature the chosen X/Y motors do not cover;
- placeholder serials or UUIDs, and sensorless homing that still needs tuning.

Warnings appear in the CLI output, `printer.cfg`, `FIRMWARE.md`, `VERIFY.md`,
`WIRING_AND_BOM.md` and `manifest.json`.

## Host setup

[`docs/HOST_SETUP.md`](docs/HOST_SETUP.md) walks through Klipper and
Mainsail/Fluidd installation, firmware flashing, USB and CAN device discovery,
filling the placeholders, first start, calibration and slicer configuration.

## Layout

```
generate.py              CLI
corexycfg/
  model.py               data loading, selection resolution, validation
  render.py              printer.cfg, FIRMWARE.md, VERIFY.md and WIRING_AND_BOM.md generation
  geometry.py            bed, gantry and leveling geometry
  validate.py            structural and compatibility checks
data/
  printers.json          frame families, revisions, geometry tables
  boards.json            mainboard pins, firmware options, CAN capability
  machines.json          8 prebuilt machines a changer fits (imported)
  changer.json           the YUDX package this generator includes
  motion_motors.json     X/Y/Z stepper motors and their rated currents
  motor_vendors.json     motor manufacturers and their NEMA lineups (reference)
  thermistors.json       bed thermistors
  mains.json             wall supplies
  toolheads.json         the source repository's toolhead boards (engine only)
  toolhead_designs.json  the source repository's designs and credits (engine only)
  toolhead_components.json  extruder, hotend, motor, fan and RGB values (engine only)
  probes.json            the source repository's probe types (engine only)
  can_adapters.json      USB-to-CAN adapters (engine only)
schemas/                 generated JSON schemas, one per catalog
tools/                   import_catalog, corpus_check, build_compat, gen_schemas,
                         check_sources, sync_docs, klipper_dicts, accel_check,
                         host_check.sh, clone_klipper.sh
reference/               downloaded upstream configs (provenance only)
docs/
  index.html             guided phone-friendly form (GitHub Pages entry point)
  app.js                 Pyodide runner and step logic
  sw.js                  offline cache for the form
  data/, corexycfg/      runtime copy of the catalogs and generator, kept in sync
                         by tests/test_web_form.py
  styles.css             mobile layout
  CUSTOM_BUILD.md        build a custom printer: what you supply, what to measure
  FIELD_GUIDE.md         every question, answer by answer
  RESEARCH.md            sources, firmware matrix, risks
  DATA_MODEL.md          schema and extension guide
  HOST_SETUP.md          installation and commissioning guide
  HARDWARE.md            generated hardware page
tests/                   unit suite, golden bundles and Playwright browser tests
.github/workflows/
  test.yml               cross-platform suite (Linux, ARM, macOS, Windows)
  browser-tests.yml      Playwright: desktop Chromium, iPhone WebKit, Android
  klipper-floor.yml      parse and load every bundle against a pinned Klipper
  klipper-latest.yml     same against Klipper master (scheduled drift check)
  source-links.yml       weekly source URL check; source-links-pr.yml on demand
  live-smoke.yml         every published Pages file returns HTTP 200
  generate.yml           browser/iOS form that runs the generator and uploads a bundle
  generate-advanced.yml  paste any full CLI argument string
.devcontainer/
  devcontainer.json      Python Codespaces environment
out/                     generated bundles (git-ignored)
README.md, LICENSE, .gitignore
```

## What each link is for

| Link | What it contains / when to use it |
| --- | --- |
| [`docs/CUSTOM_BUILD.md`](docs/CUSTOM_BUILD.md) | Build a custom printer: the dock row, what to measure, what the generator needs |
| [`data/printers.json`](data/printers.json) | Frame families, revisions and per-size X/Y/Z geometry tables |
| [`data/boards.json`](data/boards.json) | Mainboard pin maps, firmware options, variants and CAN capability |
| [`data/machines.json`](data/machines.json) | Prebuilt machines a changer fits, with size and provenance |
| [`docs/FIELD_GUIDE.md`](docs/FIELD_GUIDE.md) | Every question in the form, explained |
| [`docs/RESEARCH.md`](docs/RESEARCH.md) | Where every value came from: upstream URLs, firmware matrix, risks |
| [`docs/DATA_MODEL.md`](docs/DATA_MODEL.md) | Field-by-field schema and instructions for adding hardware |
| [`docs/HOST_SETUP.md`](docs/HOST_SETUP.md) | End-to-end host, firmware, CAN, calibration and first-print guide |
| [`docs/HARDWARE.md`](docs/HARDWARE.md) | Generated hardware reference for the catalogs, including the source repository's parts. Regenerate with `python tools/build_compat.py` |
| [`reference/`](reference/) | Downloaded upstream configs (Klipper, Voron Design, BTT, Mellow, LDO, FYSETC). Reference only — do not hand-edit |
| [`tests/`](tests/) | Unit suite, golden bundles and browser tests; run with `python -m unittest discover -s tests -t tests` |
| [`.github/workflows/generate.yml`](.github/workflows/generate.yml) | GitHub Actions form that runs the generator from a browser/iOS and uploads the bundle as an artifact |
| [`.devcontainer/devcontainer.json`](.devcontainer/devcontainer.json) | Codespaces Python environment for running the CLI interactively in a browser |
| [`docs/index.html`](docs/index.html) | Guided step-by-step web form that runs the generator in your browser with Pyodide |
| [`LICENSE`](LICENSE) | GPL-3.0 licence for this repository |

## Things to confirm on your machine

- The mainboard MCU serial, or its CAN UUID
- The bed thermistor type
- The real Z-endstop X/Y position if you fitted a physical switch
- DIAG pins and StallGuard thresholds if X/Y home by motor stall
- Rotation distances, PID values and pressure advance
- Input-shaper frequencies
- The dock row position and the clearance to each dock
- Every pin the package uses

These depend on the physical build and wiring. The generator does not guess
them, and structural validation cannot replace on-printer checks.

## Recognition

Credit and thanks go to:

- [Voron Design](https://github.com/VoronDesign) for the CoreXY printer designs
  and configuration templates behind the flying-gantry and moving-bed families.
- [Klipper](https://www.klipper3d.org/) for the firmware and its example
  configuration files.
- [dumplinglab](https://github.com/dumplinglab/YUDX-tool-changer) for the YUDX
  mechanical design, the CAD, the bill of materials and the assembly guide.
- [Bondtech](https://www.bondtech.se/) for the INDX system, which the upstream
  designer names as the inspiration for this changer.

This project does not redistribute CAD or STL files. Follow each link for
models, bills of materials and licence terms.

## Toolhead design credits

<!-- BEGIN GENERATED: toolhead-credits -->
| Design | Designer / project | Link | Licence |
| --- | --- | --- | --- |
| A4T | DW-Tas / Armchair Heavy Industries | [project](https://github.com/Armchair-Heavy-Industries/A4T) | CC BY-NC-SA 4.0 |
| A5T (5015 variant) | Community remix (no single canonical upstream); Goliath A5T / MakerWorld remixes | [project](https://makerworld.com/en/models/2599437) | see project |
| A4T v2 | DW-Tas | [project](https://github.com/DW-Tas/A4Tv2) | see project |
| Afterburner | Voron Design | [project](https://github.com/VoronDesign/Voron-Afterburner) | GPL-3.0 |
| Angry | Shamoon78 | [project](https://github.com/Shamoon78/Angry_Tool_Head) | see project |
| AntHead | PrintersForAnts | [project](https://github.com/PrintersForAnts/AntHead) | see project |
| Archetype | Armchair Heavy Industries | [project](https://github.com/Armchair-Heavy-Industries/Archetype) | see project |
| Banantis | jakub874 | [project](https://github.com/jakub874/Banantis) | see project |
| Burninator | The-Duke-96 | [project](https://github.com/The-Duke-96/Burninator) | see project |
| Calamity | lukeslaboratory | [project](https://github.com/lukeslaboratory/Calamity-Toolhead) | see project |
| Crown Cooler | sneakytreesnake | [project](https://github.com/sneakytreesnake/CrownCooler) | see project |
| DK's Monolith | Kizime123 | [project](https://github.com/Kizime123/DKs-Monolith-Toolhead) | see project |
| DownDraft | Voron Design | [project](https://vorondesign.com/voron_downdraft) | see project |
| Dragon Brick | robwaldhauser | [project](https://github.com/robwaldhauser/Dragon-Brick) | see project |
| Dragon Burner v8 | chirpy2605 (community; credits MapleLeafMakers) | [project](https://github.com/chirpy2605/voron/tree/main/V0/Dragon_Burner) | see project |
| EVA | EVA-3D project | [project](https://main.eva-3d.page) | see project |
| Fibre Steam | tristanmcpherson | [project](https://github.com/tristanmcpherson/fibresteam_wiki/tree/main) | see project |
| Fibre Stream | community remix (Printables) | [project](https://www.printables.com/model/1219174-fiberstream-toolhead) | see project |
| Gustav | RCI-Nicket | [project](https://github.com/RCI-Nicket/Gustav-Railway-Toolhead) | see project |
| Hypernova | Hyperdrive Design | [project](https://hyperdrivedesign.com/products/Hypernova/hypernova_bedsligers/) | commercial |
| Jabberwocky | LDO / Fabreeko listing | [project](https://www.fabreeko.com/collections/ldo/products/jabberwocky-toolhead-and-extruder-designed-for-filament-changers) | commercial |
| Mailbox | chirpy2605 | [project](https://github.com/chirpy2605/voron/blob/main/V0/Mailbox) | see project |
| Mantis | Armchair Heavy Industries | [project](https://github.com/Armchair-Heavy-Industries/Mantis-Xol) | see project |
| Micro Saul2 | community (Printables) | [project](https://www.printables.com/model/524765-micro-saul2) | see project |
| Mini Afterburner | Voron Design | [project](https://github.com/VoronDesign/Voron-0/tree/Voron0.1) | GPL-3.0 |
| Mini Aftersherpa | PrintersForAnts | [project](https://github.com/PrintersForAnts/Mini-AfterSherpa) | see project |
| Mini Stealthburner | Voron Design | [project](https://github.com/VoronDesign/Voron-0/tree/Voron0.2r1) | GPL-3.0 |
| Mini Stealthdort | community (Printables) | [project](https://www.printables.com/model/252586-mini-stealthdort) | see project |
| Omniburner | community (Printables) | [project](https://www.printables.com/model/854317-omniburner-universial-mini-stealthburner-for-most) | see project |
| Rapid Burner | chirpy2605 | [project](https://github.com/chirpy2605/voron/tree/main/V0/Rapid_Burner) | see project |
| Rainbow Dragon | chirpy2605 | [project](https://github.com/chirpy2605/voron/tree/main/V0/Rainbow_Dragon) | see project |
| Reaper | APDMachine | [project](https://github.com/APDMachine/Reaper) | see project |
| Rx | community (MakerWorld) | [project](https://makerworld.com/en/models/2816460-rx-toolhead-v5-using-bambu-h2s-a1-gear-hotend) | see project |
| Spartacus | community (Printables) | [project](https://www.printables.com/model/745412-spartacus-the-toolhead) | see project |
| Stealthburner | Voron Design | [project](https://github.com/VoronDesign/Voron-Stealthburner) | GPL-3.0 |
| StovePipe | chirpy2605 | [project](https://github.com/chirpy2605/voron/blob/main/V0/StovePipe) | see project |
| Stormbreaker | Gr33n5murf | [project](https://github.com/Gr33n5murf/Stormbreaker-Toolhead) | see project |
| Takeoff | Kizime123 | [project](https://github.com/Kizime123/Takeoff-Toolhead) | see project |
| The Yokai | community (Printables) | [project](https://www.printables.com/model/1462701-yokai-v35-toolhead) | see project |
| Trinity | WV-design | [project](https://github.com/WV-design/Trinity-toolhead/) | see project |
| UAP | community (Printables) | [project](https://www.printables.com/model/1353685-uap-v6) | see project |
| V4 | community (Printables) | [project](https://www.printables.com/model/1133951-v4-toolhead-ideal-for-mmu-for-sv08-and-any-voron-g) | see project |
| V5 | community (MakerWorld) | [project](https://www.printables.com/model/1285962-v5-toolhead-orbiter-v225-bambulab-edition-for-sv08) | see project |
| Xenomorph | community (Printables) | [project](https://www.printables.com/model/1002270-xenomorph-toolhead-for-sovol-sv08) | see project |
| Xol | DW-Tas / Armchair Heavy Industries | [project](https://github.com/Armchair-Heavy-Industries/Xol-Toolhead) | see project |
| Yavoth | chirpy2605 | [project](https://github.com/chirpy2605/voron/blob/main/V0/Yavoth) | see project |
<!-- END GENERATED: toolhead-credits -->

The source repository's component starting values stay in
[`data/toolhead_components.json`](data/toolhead_components.json) for the engine.
They do not describe the YUDX parts: the package supplies those. Verify every
value against the part you fitted and calibrate on the printer.

## Full source and credit index

Moved to [`docs/CREDITS.md`](docs/CREDITS.md): every upstream project,
document and designer whose work feeds this generator, with links. Per-value
provenance is in [`docs/RESEARCH.md`](docs/RESEARCH.md) and the `sources[]`
field of each catalog file; per-design credits are the table above.

## Slicer setup

The generated `PRINT_START` macro expects BED and EXTRUDER parameters. In
OrcaSlicer/PrusaSlicer/SuperSlicer, set start G-code to:

```
PRINT_START BED={bed_temperature} EXTRUDER={nozzle_temperature[0]}
```

Adjust the variable names to your slicer, add your purge line, and set `PRINT_END`
as the end G-code.

## Publishing

GitHub Pages serves the `/docs` folder; pushing to `main` updates the live form.
Pages is not available on a private repository without a paid plan, so this
repository is public — the rest of the workspace stays private. The runtime copies in `docs/` must match the root
generator; `tests/test_web_form.py` enforces that.

## License

GPL-3.0 — see [`LICENSE`](LICENSE). Upstream Klipper and Voron Design configuration
files kept in `reference/` are also GPL-3.0; their sources and provenance are
documented in [`docs/RESEARCH.md`](docs/RESEARCH.md). Toolhead designs keep their
own licences, linked in the credits table above.
