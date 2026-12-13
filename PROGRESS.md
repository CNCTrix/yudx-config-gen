# PROGRESS — yudx-config-gen

Updated: 2026-12-13. This file is the shared handoff: what is true now, then the
exact next step. No hardware has been tested here; never say it has.

## What this repository is

- The config generator for the YUDX 8-tool changer: it writes the machine side of
  a Klipper config and puts the changer's boards, docks and files in it.
- Copied from `CNCTrix/corexy-klipper-config-gen` at `8699f0f` on 2026-12-13.
  History is kept (255 commits) and the licence is GPL-3.0. That repository stays
  the single-toolhead generator; read it, never edit it from here.
- Local clone `G:\Projects\yudx-config-gen`. Private on GitHub until the user
  publishes it.

## Done in this clone

- 2026-12-13: the repository's own name everywhere it describes itself: the
  Pages URL, the Actions and Codespaces links, `docs/HOST_SETUP.md`, the
  knowledge file, the live-site workflow, the add-hardware skill, the source
  checker and the generated-file header. The source name stays only where it is
  provenance: the credit in `README.md`, line 10 here, and `AGENTS.md`.
- 2026-12-13: review against `yudx-klipper` after the user said the toolhead has
  one extruder. Fixed: only `[extruder]` carries the step, direction, enable and
  motion numbers now (`[extruder1..7]` are heaters and thermistors only, as in
  `tool_1.cfg`), the shared extruder takes the YUDX numbers, `[save_variables]`
  is written, and no starter macros are written because yudx supplies
  `PRINT_START` and `PRINT_END`. `tests/test_yudx_contract.py` holds the rules.
- 2026-12-13: measured overlap with the package: 32 sections, all of
  `00_config.cfg` plus `tool_0..7.cfg`, are written by both sides, so a bundle
  must replace those files and never sit next to them. `check_conflicts.py`
  reports them. A merged file with only `01_core`..`08_compat` has 121 sections
  and no duplicate, but it has no `T0`..`T7` or `_VARS_Tn` macros: those are
  inside the tool files, mixed with the hardware. That split is the open issue.
- 2026-12-13: the changer hardware layer, first step. `--changer yudx` with
  `--heater-board hydra|micro4`, `--carriage tool-lite|direct` and `--tools 1..8`.
  It writes the rear board MCUs, `[extruder]` and `[extruder1]`..`[extruder7]`
  with their heater and thermistor pins, a dock fan and a heater check per tool,
  the Hydra controller fan, the Omron probe as `^toolhead:io22`, and the part
  and hotend fans on the carriage. The single-toolhead extruder, probe, fan and
  hotend fan are left out when the changer is on. Pin maps live in
  `data/changer.json`, copied from `CNCTrix/yudx-klipper`; `tests/test_changer.py`
  holds 12 tests.
- `python -m unittest discover -s tests -t tests` runs 448 tests, OK, 8 skipped.
  `python generate.py --list` prints the two printers and the board catalog.

## Not verified

- Nothing has been run on hardware.

## What it does today

- Exactly what the source makes: `generate.py` writes a single-toolhead CoreXY
  config from `data/`, and the browser form in `docs/` runs the same code under
  Pyodide. Nothing in it knows about a changer.
- `corexycfg/` is the engine (`model.py`, `geometry.py`, `render.py`,
  `validate.py`), `data/` the catalogs, `tests/` the suite, `docs/` the form and
  the pages.

## What it must become

| Area | Change |
|---|---|
| Shapes | flying gantry AB or AWD; fixed gantry with a rising bed and 2, 3 or 4 Z motors |
| Toolhead | the single-toolhead choices go: one shared extruder, eight hotends |
| Heater board | Pulsar3D Hydra, or four Mellow Fly Micro 4 with two hotends each |
| Carriage | Mellow Fly Tool-Lite CAN, or direct wiring to the mainboard |
| Probe | Omron D2F-01 on the toolhead |
| Docks | dock mount (flying gantry, fixed gantry, frame top), row origin, pitch, fit check against the build area |
| Changer files | the `toolchanger/` files of `CNCTrix/yudx-klipper`, pinned by version |
| Documents | `FIRMWARE.md`, `WIRING_AND_BOM.md`, `VERIFY.md` rewritten for eight tools |

## Rules that carry over

- GPL-3.0. Keep the source repository credited in `README.md`.
- No prices: link the seller's listing instead.
- No hardware claim from simulation. Say what was tested and what was not.
- One topic per commit. Commit as
  `CNCTrix <198476193+CNCTrix@users.noreply.github.com>`.

## Exact next step

The dock row: dock mount, T0 dock centre, pitch, height, the fit check against
the build area, and the `_TOOLHEAD_CFG` values the changer macros read. Then the
macro files themselves, pinned to a `CNCTrix/yudx-klipper` version.

Not done: no dock row, no dock LEDs, no macro files, no adapter. The README still
describes the source repository's single-toolhead generator below its opening
note.
