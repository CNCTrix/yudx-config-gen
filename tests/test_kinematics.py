"""Monolith joins CoreXY as a gantry family.

Klipper lists no `monolith` kinematics. A Monolith gantry is a CoreXY machine,
so the config says `corexy` and the family label is recorded beside it.
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import generate
from corexycfg.model import Catalog, ConfigError, KINEMATICS
from corexycfg.render import render_printer_cfg

BOARD = "mellow_flyboard_407zg"
NOTE = "Monolith gantry: Klipper moves it as corexy"


class KinematicsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = Catalog()

    def resolve(self, printer="flying_gantry", board=BOARD, **kwargs):
        return self.catalog.resolve(printer, None, "300", board, None, None, **kwargs)

    def test_corexy_is_the_default_family(self):
        selection = self.resolve()
        self.assertEqual(selection.kinematics, "corexy")
        self.assertEqual(selection.klipper_kinematics, "corexy")
        config = render_printer_cfg(selection, "2026-12-13")
        self.assertIn("kinematics: corexy", config)
        self.assertNotIn(NOTE, config)

    def test_monolith_is_written_as_corexy(self):
        selection = self.resolve(kinematics="monolith")
        self.assertEqual(selection.kinematics, "monolith")
        self.assertEqual(selection.klipper_kinematics, "corexy")
        config = render_printer_cfg(selection, "2026-12-13")
        self.assertIn("kinematics: corexy", config)
        self.assertIn(NOTE, config)
        self.assertNotIn("kinematics: monolith", config)

    def test_monolith_awd_uses_generic_cartesian(self):
        selection = self.resolve(kinematics="monolith", xy_drive="awd")
        self.assertEqual(selection.kinematics, "monolith")
        self.assertEqual(selection.klipper_kinematics, "generic_cartesian")
        config = render_printer_cfg(selection, "2026-12-13")
        self.assertIn("kinematics: generic_cartesian", config)
        self.assertIn(NOTE, config)

    def test_every_family_resolves_to_a_klipper_value(self):
        for family in KINEMATICS:
            with self.subTest(family=family):
                selection = self.resolve(kinematics=family)
                self.assertIn(
                    selection.klipper_kinematics,
                    {"corexy", "generic_cartesian"},
                )

    def test_an_unknown_family_is_refused(self):
        with self.assertRaises(ConfigError) as caught:
            self.resolve(kinematics="deltesian")
        self.assertIn("unknown kinematics", str(caught.exception))
        self.assertEqual(caught.exception.reason, "kinematics")

    def test_the_manifest_records_the_family(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bundle"
            generate.main([
                "--printer", "flying_gantry", "--bed", "350",
                "--board", "octopus_v1_1", "--kinematics", "monolith",
                "--out", str(out),
            ])
            manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
            config = (out / "printer.cfg").read_text(encoding="utf-8")
        self.assertEqual(manifest["selection"]["kinematics"], "monolith")
        self.assertIn("kinematics: corexy", config)
        self.assertNotIn("kinematics: monolith", config)


if __name__ == "__main__":
    unittest.main()
