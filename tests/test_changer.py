"""`--changer yudx`: leave the single-toolhead parts out, include the package.

The hardware the changer needs (rear heater boards, the carriage board, the eight
hotends on one shared extruder, the dock fans, the Omron probe) stays in
CNCTrix/yudx-klipper. This generator writes the machine side and the include
line, so the two cannot define the same section twice.
"""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path

import generate
from corexycfg.model import Catalog, ConfigError
from corexycfg.render import (
    render_firmware_md,
    render_printer_cfg,
    render_wiring_md,
)
from corexycfg.validate import validate_config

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
        self.assertIn("[probe]", config)
        self.assertIn("[fan]", config)
        self.assertNotIn("toolchanger/", config)

    def test_changer_leaves_the_single_toolhead_parts_out(self):
        names = sections(self.render(changer="yudx"))
        for absent in ("extruder", "probe", "fan", "heater_fan hotend_fan"):
            self.assertNotIn(absent, names, f"the package owns [{absent}]")

    def test_changer_includes_the_package(self):
        config = self.render(changer="yudx")
        self.assertIn("[include toolchanger/*.cfg]", config)
        self.assertIn("CNCTrix/yudx-klipper", config)

    def test_changer_homes_z_on_the_package_probe(self):
        config = self.render(changer="yudx")
        z = config.split("[stepper_z]", 1)[1].split("\n[", 1)[0]
        self.assertIn("endstop_pin: probe:z_virtual_endstop", z)

    def test_changer_writes_no_starter_macros(self):
        selection = self.resolve(changer="yudx")
        self.assertFalse(selection.starters)
        self.assertNotIn("[gcode_macro PRINT_START]", self.render(changer="yudx"))

    def test_changer_rejects_a_toolhead_board(self):
        with self.assertRaises(ConfigError) as caught:
            self.catalog.resolve(
                "flying_gantry",
                None,
                "350",
                BOARD,
                "btt_ebb36_42_can_v1_2",
                "can",
                changer="yudx",
            )
        # Either the board rejects the toolhead or the changer refuses it; both
        # stop the run before a config is written.
        self.assertIn(caught.exception.reason, {"changer-carriage", "board-variant"})

    def test_unknown_changer_is_rejected(self):
        with self.assertRaises(ConfigError) as caught:
            self.resolve(changer="other")
        self.assertEqual(caught.exception.reason, "changer")

    def test_the_bundle_records_the_eight_hotend_row(self):
        selection = self.resolve(changer="yudx")
        self.assertEqual(selection.dock_tools, 8)
        self.assertEqual(selection.dock_row_mm, 280)
        self.assertIsNone(self.resolve().dock_tools)

    def test_a_narrow_bed_warns_about_the_row(self):
        selection = self.catalog.resolve(
            "moving_bed", None, "250", BOARD, None, None, changer="yudx"
        )
        report = validate_config(
            render_printer_cfg(selection, "2026-12-13"), selection
        )
        self.assertTrue(
            any("eight-dock row needs 280 mm" in warning for warning in report.warnings),
            report.warnings,
        )

    def test_a_wide_bed_has_no_row_warning(self):
        selection = self.resolve(changer="yudx")
        report = validate_config(
            render_printer_cfg(selection, "2026-12-13"), selection
        )
        self.assertFalse(
            any("dock row" in warning for warning in report.warnings), report.warnings
        )

    def test_bundle_and_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bundle"
            code = generate.main(
                [
                    "--printer", "flying_gantry",
                    "--bed", "350",
                    "--board", BOARD,
                    "--changer", "yudx",
                    "--out", str(out),
                ]
            )
            self.assertEqual(code, 0)
            manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
            changer = manifest["selection"]["changer"]
            self.assertEqual(changer["id"], "yudx")
            self.assertEqual(changer["include"], "toolchanger/*.cfg")
            self.assertEqual(
                changer["dock_row"], {"pitch_mm": 40, "tools": 8, "row_mm": 280}
            )
            config = (out / "printer.cfg").read_text(encoding="utf-8")
            self.assertIn("[include toolchanger/*.cfg]", config)
            # No starter file: the package brings PRINT_START and PRINT_END.
            self.assertFalse((out / "essential_macros.cfg").exists())

    def test_the_cli_writes_the_changer_without_being_asked(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bundle"
            code = generate.main(
                [
                    "--printer", "flying_gantry",
                    "--bed", "350",
                    "--board", BOARD,
                    "--out", str(out),
                ]
            )
            self.assertEqual(code, 0)
            config = (out / "printer.cfg").read_text(encoding="utf-8")
            self.assertIn("[include toolchanger/*.cfg]", config)
            manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["selection"]["changer"]["id"], "yudx")

    def test_a_single_toolhead_answer_is_refused(self):
        with self.assertRaises(ConfigError) as caught:
            self.resolve(changer="yudx", probe_id="bltouch")
        self.assertEqual(caught.exception.reason, "changer-toolhead")
        self.assertIn("--probe", str(caught.exception))

    def test_the_wiring_page_leaves_the_toolhead_to_the_package(self):
        text = render_wiring_md(self.resolve(changer="yudx"))
        self.assertIn("Toolhead wiring: the YUDX package", text)
        self.assertIn("CNCTrix/yudx-klipper", text)
        self.assertNotIn("toolhead cable bundle", text)
        self.assertNotIn("Toolhead wiring: direct to the mainboard", text)

    def test_the_firmware_page_does_not_flash_the_package(self):
        text = render_firmware_md(self.resolve(changer="yudx"))
        section = text.split("## Toolhead wiring", 1)[1]
        self.assertIn("YUDX package", section)
        section = section.split("## Flash the mainboard", 1)[0]
        self.assertIn("YUDX package", section)
        self.assertNotIn("Traditional wiring", section)

    def test_the_bundle_provides_the_pause_commands_the_package_renames(self):
        config = render_printer_cfg(self.resolve(changer="yudx"), "2026-12-13")
        # 07_recovery.cfg renames PAUSE, RESUME, CLEAR_PAUSE and CANCEL_PRINT;
        # [pause_resume] is what registers them. Klipper stops at start when one
        # of the renames has no command to rename.
        for section in ("[pause_resume]", "[virtual_sdcard]", "[display_status]",
                        "[respond]"):
            self.assertIn(section, config)

    def test_a_changer_bundle_rebuilds_from_its_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "one"
            second = Path(tmp) / "two"
            self.assertEqual(
                generate.main(
                    [
                        "--printer", "moving_bed",
                        "--bed", "300",
                        "--board", "octopus_v1_1",
                        "--out", str(first),
                    ]
                ),
                0,
            )
            code = generate.main(
                [
                    "--from-manifest", str(first / "manifest.json"),
                    "--out", str(second),
                ]
            )
            self.assertEqual(code, 0)
            config = (second / "printer.cfg").read_text(encoding="utf-8")
            self.assertIn("[include toolchanger/*.cfg]", config)


if __name__ == "__main__":
    unittest.main()


class ChangerChoiceTests(unittest.TestCase):
    """The three YUDX hardware choices: recorded, validated, and in the config."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = Catalog()

    def resolve(self, **kwargs):
        return self.catalog.resolve(
            "flying_gantry", None, "350", BOARD, None, None, changer="yudx", **kwargs
        )

    def test_the_defaults_are_the_shipped_build(self):
        sel = self.resolve()
        self.assertEqual(sel.changer["heater_board"]["id"], "hydra")
        self.assertEqual(sel.changer["carriage"]["id"], "tool-lite")
        self.assertEqual(sel.changer["can_source"]["id"], "mainboard")

    def test_every_heater_board_is_recorded_with_its_page(self):
        for choice in ("hydra", "micro4", "tool-lite-x9", "own"):
            sel = self.resolve(heater_board=choice)
            self.assertEqual(sel.changer["heater_board"]["id"], choice)
            self.assertIn(
                "CNCTrix/yudx-klipper", sel.changer["heater_board"]["page"]
            )
            config = render_printer_cfg(sel, "2026-12-13")
            self.assertIn(
                f"# Rear heater boards: {sel.changer['heater_board']['name']}",
                config,
            )

    def test_the_carriage_and_can_source_are_written_as_comments(self):
        config = render_printer_cfg(
            self.resolve(carriage="direct", can_source="u2c"), "2026-12-13"
        )
        self.assertIn("# Carriage: No board: direct umbilical to the mainboard", config)
        self.assertIn("# CAN source: BTT U2C (USB to CAN, no power distribution)", config)

    def test_an_unknown_choice_is_refused(self):
        with self.assertRaises(ConfigError) as caught:
            self.resolve(heater_board="bogus")
        self.assertEqual(caught.exception.reason, "changer-heater_board")

    def test_the_manifest_carries_the_three_choices(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bundle"
            code = generate.main([
                "--printer", "flying_gantry", "--bed", "350", "--board", BOARD,
                "--heater-board", "tool-lite-x9", "--carriage", "direct",
                "--can-source", "bridge", "--out", str(out),
            ])
            self.assertEqual(code, 0)
            manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
            changer = manifest["selection"]["changer"]
            self.assertEqual(changer["heater_board"], "tool-lite-x9")
            self.assertEqual(changer["carriage"], "direct")
            self.assertEqual(changer["can_source"], "bridge")
            config = (out / "printer.cfg").read_text(encoding="utf-8")
            self.assertIn("board-sets/mellow-tool-lite-x9", config)
