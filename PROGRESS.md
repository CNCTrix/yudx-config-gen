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

- 2026-12-13: the join now starts in real Klipper (user: WSL2 is on this PC).
  I generated an Octopus V1.1 changer bundle, copied the package's
  `Virtual Testing/generated/*.cfg` into its `toolchanger/`, and ran Klipper's
  `scripts/test_klippy.py` with three dictionaries: `mcu` F446, `Hydra` F446,
  `toolhead` RP2040. It stopped first on
  `Existing command 'PAUSE' not found in gcode_macro rename`: the bundle had no
  `[pause_resume]`, and `07_recovery.cfg` renames PAUSE, RESUME, CLEAR_PAUSE
  and CANCEL_PRINT. The generator now writes `[pause_resume]`,
  `[virtual_sdcard]`, `[display_status]` and `[respond]` with the changer, and
  `HOST_SETUP.md` says not to add `mainsail.cfg` beside them, because that file
  defines the same sections. After that all three MCUs configured, the config
  check passed, and SET_DOCK_ROW, TEST_DOCK, CHANGE_TOOL to tool 1 and back,
  and HEAT_STATUS ran. Test-only lines in the copy: `serial: /dev/null`, PID
  values, `[force_move]`. 468 tests OK.
- 2026-12-13: the changer is the only toolhead path, and a custom build has its
  own route (user: keep what it shares with `corexy-klipper-config-gen`, drop
  the toolheads and probes the package cannot use, and do not fix on one
  printer). The form asks **Which printer are you starting from?** - My own
  build first, then the prebuilt records - and no longer asks for the
  toolchanger, a toolhead board, a mechanical design or a probe type; it is four
  steps. `generate.py` writes the changer bundle by default and refuses a
  single-toolhead answer (`--probe`, `--extruder`, `--toolhead`,
  `--toolhead-design`, `--can-adapter`, `--fans`, ...) with
  `reason=changer-toolhead`. `[include toolchanger/*.cfg]` is always written and
  no `essential_macros.cfg` is. `WIRING_AND_BOM.md` and `FIRMWARE.md` leave the
  carriage board, the hotends and the probe to the package. `--from-manifest`
  drops the recorded single-toolhead values when the manifest carries the
  changer, which fixes the rebuild that the new refusal had broken. New
  `docs/CUSTOM_BUILD.md`; `README.md` and `FIELD_GUIDE.md` rewritten around the
  two routes. 467 Python tests OK (8 skipped); 43 desktop Chromium form tests
  pass; all three workflows green on `4674859`. `--changer none` stays for the
  ancestor's engine tests, hidden from `--help` and from every page.

- 2026-12-13: cross-check with `yudx-klipper` (user: make the two behave together).
`tests/test_yudx_contract.py` now reads the real `../yudx-klipper/toolchanger/*.cfg`
when that checkout is present, instead of only a hand-kept list: no generated
section or macro may match it, the package must define `[probe]`, and the AWD
changer bundle must share nothing either. It found no overlap for flying gantry,
moving bed or AWD. The package side had one fault: its converter dropped an
existing `[include toolchanger/*.cfg]` and added nothing back; that is fixed
there (R119). 461 Python tests OK, 8 skipped.

- 2026-12-13: prebuilt printers, and the changer fixed at eight hotends (user:
leave it at the eight-hotend setup they advertise and sell; the AliExpress kit is
the all-inclusive one, or the user self-builds from the dumplinglab BOM).
`data/machines.json` records `dock_row` = 40 mm pitch, 8 tools, 280 mm row; the
import filter is CoreXY with at least that X travel. The two Voron designs carry
a `profile` (`flying_gantry` 4 Z, `moving_bed` 3 Z); the other six records stay
custom builds. New `--machine ID` starts a bundle from one record. The run and
the manifest report 8 hotends at 40 mm pitch and the 280 mm row, and a narrower
build area now warns instead of passing silently. The form has a
prebuilt-printer question and a Hotends row in the review. `FIELD_GUIDE.md`,
`chat-knowledge.json` and `README.md` send the reader to step 1 of the yudx-klipper tester page for
both parts paths: the all-inclusive kit and the upstream BOM. 457 Python tests OK, 8 skipped; the 46 form
tests pass on desktop Chromium, including the new prebuilt-printer test.
- 2026-12-13: the guided form asks about the toolchanger (user: keep the custom
build path of the original questionnaire for people who build their own). Step 1
now offers `none` or the YUDX changer. With the changer chosen, the toolhead
board, mechanical toolhead and probe questions are skipped, Z homes on the
package probe's `probe:z_virtual_endstop`, no starters are written, and the form
passes `--changer yudx`; AWD waits for a mainboard with four XY driver slots.
`docs/app.js` also loads `data/changer.json` so Pyodide can read it.
`FIELD_GUIDE.md`, `chat-knowledge.json` and `README.md` explain the question;
`tests/test_web_form.py` and a new browser test pin it. 447 Python tests OK,
8 skipped. The new browser test passes on desktop Chromium; the Pyodide
generation tests timed out here while loading Pyodide, so the changer bundle was
checked with the same arguments on the CLI instead.

- 2026-12-13: the machine catalog is filtered (user: remove the profiles the
design cannot use, then: keep any CoreXY with the size for the row).
`tools/import_catalog.py` keeps a CoreXY gantry with at least 280 mm of X
travel, the package's row length for eight 40 mm docks; the Z count is ignored
because the docks bolt to the frame. `--all` imports everything again.
`data/machines.json` went from 101 records to 8: Voron 2.4 350, Voron Trident
350, Sovol SV08, two Two Trees Sapphire Plus (300 mm) and three Tronxy X5 (X5S,
X5SA Pro, X5SA V6, one Z motor each). The tests pin the 8, the 280 mm limit and
a single-Z kept record.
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
  `00_config.cfg` plus `tool_0..7.cfg`, were written by both sides.
  `check_conflicts.py` reported them. User decided the package owns that
  hardware, so the changer layer here was removed the same day: `--changer`
  now writes only the machine side and `[include toolchanger/*.cfg]`,
  `--heater-board`, `--carriage` and `--tools` are gone (they are the
  package's `configure.py`), and `corexycfg/changer.py` plus the hardware
  catalogs in `data/changer.json` are deleted.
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

- 2026-12-13: the README listed only two rear board choices and only the
  Tool-Lite. It now names the three the package documents - your own heater
  outputs, one Hydra, four Micro 4 - and the carriage with or without a board.
  This generator chooses none of them; it writes the machine side. Docs only.

- 2026-12-13: the three changer hardware variables are now asked and recorded, as
  the user asked. `--heater-board hydra|micro4|tool-lite-x9|own`, `--carriage
  tool-lite|direct` and `--can-source mainboard|utoc|u2c|bridge`, defaults hydra /
  tool-lite / mainboard. The catalogs live in `data/changer.json` with a name and
  the package page for each. Nothing this generator writes changes with the
  answer: the choice goes into `printer.cfg` as four comment lines (rear boards,
  the page to follow, carriage, CAN source), into `manifest.json`, and into the
  summary print. The form asks the same three as "Changer hardware" in step 1 and
  shows the answer in the review. Unknown ids are refused (`changer-heater_board`
  and the same for the other two). 473 tests and 106 form tests pass.

- 2026-12-13: every hardware answer now carries its own page link, as the user
  asked, instead of a name alone. New `docs/LAYOUTS.md` lists all ten answers
  (four heater ways, two carriages, four CAN sources), each with its page in
  `CNCTrix/yudx-klipper`. The form shows "How to build this one: <link>" under
  each of the three questions and swaps it when the answer changes. README and
  FIELD_GUIDE link the page.

- 2026-12-13: all eight CNCTrix repos are PUBLIC until this work is complete (user decision,
  to restore later). Pages is enabled again from `main` / `docs`, so every hardware answer has a
  live site; Actions runs on free public minutes. Local checks stand: 473 tests, form spec.

## 2026-12-18 aligned with yudx-klipper again

- The GitHub repository `CNCTrix/yudx-config-gen` was missing (404 on 2026-12-18);
  the local clone held every commit. The repository was re-created and `main` pushed.
- Removed the retired nine Tool-Lite CAN heater layout (`tool-lite-x9`) and the
  `bridge` CAN source. The package offers one Hydra (USB), four Micro 4 (USB) or
  own outputs, and a Tool-Lite CAN on the carriage only. `--heater-board`,
  `--can-source`, the form, `data/changer.json`, `docs/LAYOUTS.md`, `FIELD_GUIDE.md`,
  the browser spec and the tests match it.
- Replaced every `docs/testers.md` link (removed in yudx-klipper R208) with
  `docs/getting-started.md` ("Start here").
- `HOST_SETUP.md`: removed the bridge-firmware paragraph, uses the package's
  `START_PRINT BED_TEMP=... EXTRUDER_TEMP=... INITIAL_TOOL=...` call instead of a
  removed `essential_macros.cfg`, fixed the duplicate section number.
- Checks: unit suite 473 tests OK (8 skipped); `tools/gen_schemas.py --check` and
  `tools/build_compat.py --check` pass. Nothing ran on hardware.

## Not verified

- Nothing has been run on hardware.

## What it does today

- `generate.py` writes a machine-side CoreXY config from `data/`, for any bed
  size and any measured frame, and the browser form in `docs/` runs the same
  code under Pyodide. `--changer yudx` (or the form's toolchanger question)
  leaves the toolhead, probe and fans to the package and adds
  `[include toolchanger/*.cfg]`.
- `corexycfg/` is the engine (`model.py`, `geometry.py`, `render.py`,
  `validate.py`), `data/` the catalogs, `tests/` the suite, `docs/` the form and
  the pages.

## What it must become

| Area | Change |
|---|---|
| Shapes | flying gantry AB or AWD; fixed gantry with a rising bed and 2, 3 or 4 Z motors |
| Toolhead | the single-toolhead choices go: one shared extruder, eight hotends |
| Probe | Omron D2F-01 on the toolhead; the package writes it, `[stepper_z]` here homes on it |
| Changer hardware | **not here** (13 Dec, user): the package writes the rear boards, the carriage board, the probe, the docks and the LEDs |
| Changer files | the `toolchanger/` files of `CNCTrix/yudx-klipper`, included with `[include toolchanger/*.cfg]` |
| Documents | `FIRMWARE.md`, `WIRING_AND_BOM.md`, `VERIFY.md` rewritten for eight tools |

## Rules that carry over

- GPL-3.0. Keep the source repository credited in `README.md`.
- No prices: link the seller's listing instead.
- No hardware claim from simulation. Say what was tested and what was not.
- One topic per commit. Commit as
  `CNCTrix <198476193+CNCTrix@users.noreply.github.com>`.

## Exact next step

Remove the ancestor's single-toolhead code that the form and the CLI no longer
reach: `data/toolheads.json`, `toolhead_designs.json`,
`toolhead_components.json`, `probes.json`, `can_adapters.json`, their paths in
`corexycfg/`, the hidden `--changer none`, and the 8 test files that drive them.
Do it as its own commit, with the golden fixtures rebuilt as changer bundles.
The electrical data stays this repository's work: the upstream
`dumplinglab/YUDX-tool-changer` is mechanical only and has no wiring.

Not verified: nothing ran on hardware. The iPhone/WebKit and Android projects of
the browser suite were not run here, and no generated bundle was loaded in
Klipper on this machine.
