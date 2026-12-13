"""The changer config must satisfy what CNCTrix/yudx-klipper checks and uses.

The source of every rule here is the yudx-klipper package, not this repository:

- `toolchanger/01_core.cfg`, `[delayed_gcode _TOOLCHANGER_CONFIG_CHECK]`, needs
  `[save_variables]`, `[fan_generic hotend_fan]`, `[extruder]`..`[extruder7]`
  and `[heater_fan dock_fan_tN]` for each tool. It reports a missing one at
  start-up.
- `toolchanger/tool_0.cfg` puts the one shared stepper on `[extruder]` only.
  `tool_1.cfg`..`tool_7.cfg` have heaters and thermistors, no step pins and no
  motion numbers, because all eight tools share that one stepper.
- `toolchanger/00_config.cfg` owns the same hardware sections, so a generated
  bundle replaces it and is never combined with it.
- yudx supplies PRINT_START, PRINT_END and the T0..T7 macros, so the generated
  bundle must not write a second copy.
"""

from __future__ import annotations

import re
import unittest

from corexycfg.model import Catalog
from corexycfg.render import render_printer_cfg

BOARD = "mellow_flyboard_407zg"


def sections(text: str) -> dict[str, str]:
    """Section name -> body, for a Klipper config."""
    found: dict[str, str] = {}
    current = None
    body: list[str] = []
    for line in text.splitlines():
        match = re.match(r"^\[([^\]\n]+)\]", line)
        if match:
            if current is not None:
                found[current] = "\n".join(body)
            current = match.group(1).strip()
            body = []
        elif current is not None:
            body.append(line)
    if current is not None:
        found[current] = "\n".join(body)
    return found


class YudxContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        catalog = Catalog()
        cls.selection = catalog.resolve(
            "flying_gantry", None, "350", BOARD, None, None, changer="yudx"
        )
        cls.config = render_printer_cfg(cls.selection, "2026-12-13")
        cls.changer = sections(cls.config)
        cls.printer = cls.changer
        cls.tools = cls.selection.changer["tools"]

    def test_startup_check_sections_are_present(self):
        for name in ("save_variables", "fan_generic hotend_fan", "probe", "fan"):
            self.assertIn(name, self.changer, f"yudx needs [{name}]")

    def test_every_tool_has_an_extruder_and_a_dock_fan(self):
        for tool in range(self.tools):
            name = "extruder" if tool == 0 else f"extruder{tool}"
            self.assertIn(name, self.changer, f"yudx needs [{name}]")
            self.assertIn(f"heater_fan dock_fan_t{tool}", self.changer)
            self.assertIn("heater_pin:", self.changer[name])
            self.assertIn("sensor_pin:", self.changer[name])

    def test_only_tool_zero_carries_the_shared_stepper(self):
        self.assertIn("step_pin:", self.changer["extruder"])
        for tool in range(1, self.tools):
            body = self.changer[f"extruder{tool}"]
            for key in (
                "step_pin",
                "dir_pin",
                "enable_pin",
                "rotation_distance",
                "gear_ratio",
                "microsteps",
            ):
                self.assertNotIn(f"{key}:", body, f"[extruder{tool}] sets {key}: {body}")

    def test_tool_zero_uses_the_yudx_extruder_numbers(self):
        body = self.changer["extruder"]
        self.assertIn("rotation_distance: 10.0", body)
        self.assertIn("gear_ratio: 46:10, 21:24", body)
        self.assertIn("min_extrude_temp: 0", body)

    def test_no_starter_macros_compete_with_yudx(self):
        self.assertFalse(self.selection.starters)
        self.assertNotIn("[gcode_macro PRINT_START]", self.config)
        self.assertNotIn("[gcode_macro PRINT_END]", self.config)
        self.assertNotIn("[include essential_macros.cfg]", self.config)

    def test_probe_is_the_z_endstop(self):
        self.assertRegex(self.changer["probe"], r"(?m)^pin: \^")
        self.assertIn("probe:z_virtual_endstop", self.changer["stepper_z"])


if __name__ == "__main__":
    unittest.main()
