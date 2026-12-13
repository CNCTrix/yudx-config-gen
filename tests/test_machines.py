"""``data/machines.json`` is a loaded catalog and is visible from ``--list``.

The machines are imported records with their own stock boards and pin maps.
Nothing generates from them yet, so these tests pin the two things that matter
today: the loader exposes every record, and ``--list`` reports them without
touching the printer, board or option sections.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from corexycfg.model import Catalog, ConfigError, index_by_id

ROOT = Path(__file__).resolve().parent.parent
MACHINES_FILE = ROOT / "data" / "machines.json"

REQUIRED_KEYS = {
    "id",
    "maker",
    "model",
    "kinematics",
    "xy_motors",
    "z_motors",
    "build_volume_mm",
    "klipper_status",
    "revision_count",
    "mainboards",
    "has_pins",
    "provenance_method",
    "provenance_sources",
}


class MachineCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = Catalog()
        cls.document = json.loads(MACHINES_FILE.read_text(encoding="utf-8"))
        cls.records = cls.document["machines"]

    def test_every_record_is_loaded(self):
        self.assertGreater(len(self.records), 0)
        self.assertEqual(list(self.catalog.machines), [r["id"] for r in self.records])
        self.assertEqual(len(self.catalog.machines), len(self.records))

    def test_machine_options_lists_every_id(self):
        self.assertEqual(self.catalog.machine_options(), list(self.catalog.machines))

    def test_records_keep_their_fields(self):
        for record in self.records:
            with self.subTest(machine=record["id"]):
                self.assertTrue(REQUIRED_KEYS <= set(record))
                # Loaded as-is: every field survives, nothing is rebuilt.
                self.assertEqual(self.catalog.machines[record["id"]], record)

    def test_a_duplicate_id_is_rejected(self):
        # The same validation every other catalog goes through.
        with self.assertRaises(ConfigError):
            index_by_id([{"id": "a"}, {"id": "a"}], "machine")

    def test_machines_are_not_printer_ids(self):
        self.assertTrue(
            set(self.catalog.machine_options()).isdisjoint(self.catalog.printer_options())
        )
        with self.assertRaises(ConfigError):
            self.catalog.resolve(
                self.records[0]["id"], None, 300, "octopus_v1_1", None, None
            )

    def test_list_reports_every_machine(self):
        result = subprocess.run(
            [sys.executable, "generate.py", "--list"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        output = result.stdout
        header = "Machines (prebuilt catalog; --machine ID starts a bundle from one):"
        self.assertIn(header, output)
        section = output.split(header, 1)[1]
        for record in self.records:
            with self.subTest(machine=record["id"]):
                self.assertIn(record["id"], section)
                self.assertIn(record["maker"], section)
                self.assertIn(record["kinematics"], section)
                self.assertIn(record["klipper_status"], section)

    def test_list_still_reports_the_generation_catalogs(self):
        result = subprocess.run(
            [sys.executable, "generate.py", "--list"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        before_machines = result.stdout.split("Machines (prebuilt catalog", 1)[0]
        for heading in ("Printers:", "Boards:", "Toolheads:", "Components:", "Probes:"):
            with self.subTest(heading=heading):
                self.assertIn(heading, before_machines)
        # The machine section is last: the generation catalogs keep their shape.
        self.assertNotIn("Machines (prebuilt catalog", before_machines)


class HotendRowTests(unittest.TestCase):
    def test_list_reports_the_hotend_row_of_each_machine(self):
        result = subprocess.run(
            [sys.executable, "generate.py", "--list"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        section = result.stdout.split("Machines (", 1)[1]
        self.assertIn("8 hotends, 280 mm row fits", section)
        self.assertNotIn("too narrow", section)
        # Only the two Voron designs have a generation profile.
        self.assertEqual(section.count("profile flying_gantry"), 1)
        self.assertEqual(section.count("profile moving_bed"), 1)
        self.assertEqual(section.count("custom only"), 6)


class PrebuiltMachineTests(unittest.TestCase):
    """``--machine ID`` fills the bed, and the shape when the record has one."""

    def run_generate(self, *args: str):
        with tempfile.TemporaryDirectory() as tmp:
            return subprocess.run(
                [sys.executable, "generate.py", *args, "--out", tmp],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )

    def test_a_voron_record_starts_a_bundle(self):
        result = self.run_generate(
            "--machine", "voron-24-350",
            "--board", "mellow_flyboard_407zg",
            "--changer", "yudx",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Voron 2.4 (350 mm)", result.stdout)
        self.assertIn("8 hotends at 40 mm pitch (280 mm row)", result.stdout)
        self.assertIn("hotends: 8 at 40 mm pitch", result.stdout)

    def test_a_record_without_a_profile_asks_for_the_shape(self):
        result = self.run_generate(
            "--machine", "tronxy-x5s-2018",
            "--board", "mellow_flyboard_407zg",
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("no generation profile", result.stderr)
        self.assertIn("--printer", result.stderr)

    def test_a_record_without_a_profile_uses_the_chosen_shape(self):
        result = self.run_generate(
            "--machine", "tronxy-x5s-2018",
            "--printer", "moving_bed",
            "--board", "mellow_flyboard_407zg",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("330x310x400 mm", result.stdout)


if __name__ == "__main__":
    unittest.main()
