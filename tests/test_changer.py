"""The YUDX changer hardware layer: heater board, carriage, Omron probe."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path

import generate
from corexycfg.model import Catalog, ConfigError
from corexycfg.render import render_printer_cfg

BOARD = "mellow_flyboard_407zg"


def sections(config: str) -> list[str]:
    return re.findall(r"^\[([^\]]+)\]", config, flags=re.MULTILINE)


class ChangerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = Catalog()

    def resolve(self, **kwargs):
        return self.catalog.resolve(
            "flying_gantry", None, "350", BOARD, None, None, **kwargs
        )

    def render(self, **kwargs) -> str:
        return render_printer_cfg(self.resolve(**kwargs), "2026-12-13")

    def test_no_changer_keeps_the_single_toolhead(self):
        config = self.render()
        self.assertIn("[extruder]", config)
        self.assertNotIn("[mcu Hydra]", config)
        self.assertNotIn("dock_fan_t0", config)

    def test_hydra_holds_eight_hotends_and_their_dock_fans(self):
        config = self.render(changer="yudx")
        found = sections(config)
        self.assertIn("mcu Hydra", found)
        self.assertIn("mcu toolhead", found)
        self.assertEqual(found.count("extruder"), 1)
        for tool in range(8):
            name = "extruder" if tool == 0 else f"extruder{tool}"
            self.assertIn(name, found)
            self.assertIn(f"heater_fan dock_fan_t{tool}", found)
            self.assertIn(f"verify_heater {name}", found)
        self.assertIn("heater_pin: Hydra:PE9", config)
        self.assertIn("sensor_pin: Hydra:PA7", config)
        self.assertIn("pin: Hydra:PC9", config)
        self.assertIn("controller_fan hydra_fan", found)

    def test_micro4_pairs_two_hotends_on_each_board(self):
        config = self.render(changer="yudx", heater_board="micro4", tools=4)
        found = sections(config)
        self.assertIn("mcu HOTEND_1_2", found)
        self.assertIn("mcu HOTEND_3_4", found)
        self.assertNotIn("mcu HOTEND_5_6", found)  # only two boards for four tools
        self.assertNotIn("mcu Hydra", found)
        self.assertIn("heater_pin: HOTEND_1_2:gpio20", config)
        self.assertIn("heater_pin: HOTEND_1_2:gpio21", config)
        self.assertIn("heater_pin: HOTEND_3_4:gpio20", config)
        self.assertIn("sensor_pin: HOTEND_1_2:gpio28", config)
        self.assertIn("pin: HOTEND_1_2:gpio16", config)
        self.assertNotIn("controller_fan hydra_fan", found)

    def test_tool_lite_carries_the_extruder_fans_and_probe(self):
        config = self.render(changer="yudx")
        self.assertIn("step_pin: toolhead:gpio24", config)
        self.assertIn("dir_pin: !toolhead:gpio23", config)
        self.assertIn("enable_pin: !toolhead:gpio29", config)
        self.assertIn("pin: ^toolhead:io22", config)
        self.assertIn("pin: toolhead:io13", config)
        self.assertIn("pin: toolhead:io14", config)
        # One probe only, and no single-toolhead hotend fan.
        self.assertEqual(sections(config).count("probe"), 1)
        self.assertNotIn("heater_fan hotend_fan", sections(config))

    def test_direct_wiring_uses_no_carriage_board(self):
        config = self.render(changer="yudx", carriage="direct")
        found = sections(config)
        self.assertIn("mcu Hydra", found)
        self.assertNotIn("mcu toolhead", found)
        self.assertNotIn("toolhead:", config)
        self.assertIn("[probe]", config)

    def test_fewer_tools_write_fewer_sections(self):
        config = self.render(changer="yudx", tools=2)
        found = sections(config)
        self.assertIn("extruder1", found)
        self.assertNotIn("extruder2", found)
        self.assertIn("heater_fan dock_fan_t1", found)
        self.assertNotIn("heater_fan dock_fan_t2", found)

    def test_the_omron_probe_keeps_its_pull_up(self):
        config = self.render(changer="yudx")
        probe = config.split("[probe]", 1)[1].split("[", 1)[0]
        self.assertIn("pin: ^toolhead:io22", probe)
        self.assertNotIn("~", probe)
        self.assertNotIn("!", probe.split("pin:", 1)[1].splitlines()[0])
        self.assertIn("samples_tolerance: 0.05", probe)

    def test_the_changer_options_need_the_changer(self):
        with self.assertRaises(ConfigError) as caught:
            self.resolve(heater_board="hydra")
        self.assertIn("--changer yudx", str(caught.exception))

    def test_unknown_changer_parts_are_refused(self):
        with self.assertRaises(ConfigError):
            self.resolve(changer="yudx", heater_board="hydra2")
        with self.assertRaises(ConfigError):
            self.resolve(changer="yudx", carriage="ebb")

    def test_a_tool_count_outside_one_to_eight_is_refused(self):
        with self.assertRaises(ConfigError):
            self.resolve(changer="yudx", tools=9)
        with self.assertRaises(ConfigError):
            self.resolve(changer="yudx", tools=0)

    def test_a_toolhead_board_cannot_be_added_to_the_changer(self):
        with self.assertRaises(ConfigError) as caught:
            self.resolve(changer="yudx", toolhead_id="btt_ebb36_42_can_v1_1")
        self.assertIn("--carriage", str(caught.exception))

    def test_the_manifest_records_the_changer(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bundle"
            generate.main([
                "--printer", "flying_gantry", "--bed", "350",
                "--board", "octopus_v1_1", "--changer", "yudx",
                "--heater-board", "micro4", "--carriage", "direct",
                "--tools", "6", "--out", str(out),
            ])
            manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
            config = (out / "printer.cfg").read_text(encoding="utf-8")
        self.assertEqual(
            manifest["selection"]["changer"],
            {"id": "yudx", "heater_board": "micro4", "carriage": "direct",
             "tools": 6},
        )
        self.assertIn("mcu HOTEND_5_6", config)
        self.assertNotIn("mcu toolhead", config)


if __name__ == "__main__":
    unittest.main()
