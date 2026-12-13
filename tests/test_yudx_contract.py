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

from corexycfg.model import Catalog
from corexycfg.render import render_printer_cfg

BOARD = "mellow_flyboard_407zg"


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


if __name__ == "__main__":
    unittest.main()
