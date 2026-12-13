"""The generated config must not define what the yudx package already defines.

The list below is the hardware the package owns, read from its files:

- `toolchanger/00_config.cfg`: `[mcu Hydra]`, `[mcu toolhead]`,
  `[save_variables]`, `[fan]`, `[fan_generic hotend_fan]`,
  `[controller_fan hydra_fan]`, `[probe]`.
- `toolchanger/tool_0.cfg`..`tool_7.cfg`: `[extruder]`..`[extruder7]`, their
  `[heater_fan dock_fan_tN]`, their `[verify_heater extruderN]`, `[T0]`..`[T7]`
  and the `_VARS_Tn` variables.

Klipper refuses to start when one section is defined twice, so the generator
writes the machine side only and adds `[include toolchanger/*.cfg]`.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from corexycfg.model import Catalog
from corexycfg.render import render_printer_cfg

BOARD = "mellow_flyboard_407zg"

# The sibling checkout, when there is one. The list below is a copy that can go
# stale; these files are the package itself, so the tests read them when present.
PACKAGE_DIR = Path(__file__).resolve().parents[2] / "yudx-klipper" / "toolchanger"
HAS_PACKAGE = PACKAGE_DIR.is_dir()


def package_sections(tools: int = 8) -> set[str]:
    names = {
        "mcu Hydra",
        "mcu toolhead",
        "save_variables",
        "fan",
        "fan_generic hotend_fan",
        "controller_fan hydra_fan",
        "probe",
        "extruder",
    }
    for tool in range(tools):
        suffix = "" if tool == 0 else str(tool)
        names.add(f"extruder{suffix}")
        names.add(f"heater_fan dock_fan_t{tool}")
        names.add(f"verify_heater extruder{suffix}")
    return names


def sections(config: str) -> set[str]:
    return {name.strip() for name in re.findall(r"^\[([^\]\n]+)\]", config, re.M)}


def macros(config: str) -> set[str]:
    return {
        name.strip()
        for name in re.findall(r"^\[gcode_macro\s+([^\]\n]+)\]", config, re.M)
    }


def package_text() -> str:
    return "\n".join(
        path.read_text(encoding="utf-8", errors="replace")
        for path in sorted(PACKAGE_DIR.glob("*.cfg"))
    )


class YudxContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.selection = Catalog().resolve(
            "flying_gantry", None, "350", BOARD, None, None, changer="yudx"
        )
        cls.config = render_printer_cfg(cls.selection, "2026-12-13")
        cls.names = sections(cls.config)

    def test_no_package_section_is_written(self):
        overlap = sorted(self.names & package_sections())
        self.assertEqual(
            overlap,
            [],
            "these sections belong to the yudx package: " + ", ".join(overlap),
        )

    def test_the_package_is_included(self):
        include = f"[include {self.selection.changer['include']}]"
        self.assertIn(include, self.config)

    def test_the_z_endstop_names_the_package_probe(self):
        self.assertIn("endstop_pin: probe:z_virtual_endstop", self.config)

    def test_the_machine_side_is_still_written(self):
        for present in (
            "stepper_x",
            "stepper_y",
            "stepper_z",
            "heater_bed",
            "quad_gantry_level",
            "safe_z_home",
        ):
            self.assertIn(present, self.names)

    def test_no_macro_the_package_owns(self):
        for name in ("PRINT_START", "PRINT_END", "CHANGE_TOOL", "PAUSE", "RESUME"):
            self.assertNotIn(f"gcode_macro {name}", self.names)


@unittest.skipUnless(HAS_PACKAGE, f"no package checkout at {PACKAGE_DIR}")
class PackageFileTests(unittest.TestCase):
    """The package's own files, not the hand-kept list above.

    Klipper refuses to start when one section is defined twice, so a section or
    macro that both sides write is a hard failure on the printer, not a style
    question. Reading the files catches a package change the list above misses.
    """

    @classmethod
    def setUpClass(cls) -> None:
        text = package_text()
        cls.package_sections = sections(text)
        cls.package_macros = macros(text)
        cls.selection = Catalog().resolve(
            "flying_gantry", None, "350", BOARD, None, None, changer="yudx"
        )
        cls.config = render_printer_cfg(cls.selection, "2026-12-13")
        cls.names = sections(cls.config)

    def test_no_section_of_the_package_files_is_written(self):
        overlap = sorted(self.names & self.package_sections)
        self.assertEqual(
            overlap,
            [],
            "the package files define these too: " + ", ".join(overlap),
        )

    def test_no_macro_of_the_package_files_is_written(self):
        overlap = sorted(macros(self.config) & self.package_macros)
        self.assertEqual(
            overlap,
            [],
            "the package files define these macros too: " + ", ".join(overlap),
        )

    def test_the_package_files_define_the_probe_the_machine_homes_on(self):
        self.assertIn("probe", self.package_sections)
        self.assertIn("endstop_pin: probe:z_virtual_endstop", self.config)

    def test_an_awd_changer_bundle_shares_nothing_with_the_package(self):
        selection = Catalog().resolve(
            "flying_gantry", None, "350", "octopus_max_ez", None, None,
            xy_drive="awd", changer="yudx",
        )
        names = sections(render_printer_cfg(selection, "2026-12-13"))
        self.assertEqual(sorted(names & self.package_sections), [])


if __name__ == "__main__":
    unittest.main()
