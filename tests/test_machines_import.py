"""The imported machine catalog matches its source, its schema and itself.

The source of truth is a checkout of ``klipper-machine-catalog`` next to this
repository. Tests that need it skip when it is absent, so a lone clone still
validates the committed ``data/machines.json``.
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tools.gen_schemas import DATA_DIR, SCHEMA_DIR
from tools.import_catalog import DEFAULT_CATALOG, CatalogError, build_document, render
from tools.schema_lite import validate

MACHINES_FILE = DATA_DIR / "machines.json"
SCHEMA_FILE = SCHEMA_DIR / "machines.schema.json"

HAS_SOURCE = DEFAULT_CATALOG.is_dir()
skips_without_source = unittest.skipUnless(
    HAS_SOURCE, f"no catalog checkout at {DEFAULT_CATALOG}"
)

REQUIRED_KEYS = {
    "id",
    "maker",
    "model",
    "kinematics",
    "xy_motors",
    "z_motors",
    "build_volume_mm",
    "dock_row",
    "profile",
    "klipper_status",
    "revision_count",
    "mainboards",
    "has_pins",
    "provenance_method",
    "provenance_sources",
}


def load_machines() -> dict:
    return json.loads(MACHINES_FILE.read_text(encoding="utf-8"))


def source_records() -> list[dict]:
    return [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(DEFAULT_CATALOG.glob("*.json"))
    ]


class CommittedFileTests(unittest.TestCase):
    def test_file_is_present_and_shaped(self):
        document = load_machines()
        self.assertEqual(document["schema_version"], 1)
        self.assertIsInstance(document["description"], str)
        self.assertGreater(len(document["description"]), 100)
        self.assertGreater(len(document["machines"]), 0)

    def test_every_record_has_the_declared_keys(self):
        for machine in load_machines()["machines"]:
            with self.subTest(machine=machine["id"]):
                self.assertEqual(set(machine), REQUIRED_KEYS)
                self.assertIsInstance(machine["has_pins"], bool)
                self.assertIsInstance(machine["revision_count"], int)
                self.assertEqual(
                    set(machine["build_volume_mm"]), {"x", "y", "z"}
                )

    def test_every_record_validates_against_the_generated_schema(self):
        self.assertTrue(SCHEMA_FILE.exists(), "run python tools/gen_schemas.py")
        schema = json.loads(SCHEMA_FILE.read_text(encoding="utf-8"))
        document = load_machines()
        validate(document, schema)
        for machine in document["machines"]:
            with self.subTest(machine=machine["id"]):
                validate(machine, schema["properties"]["machines"]["items"])

    def test_every_record_states_the_eight_hotend_row(self):
        row = {"pitch_mm": 40, "tools": 8, "row_mm": 280}
        for machine in load_machines()["machines"]:
            with self.subTest(machine=machine["id"]):
                self.assertEqual(machine["dock_row"], row)
                # The changer is eight hotends; a wider frame adds none.
                self.assertGreaterEqual(machine["build_volume_mm"]["x"], row["row_mm"])

    def test_only_the_two_voron_designs_carry_a_generation_profile(self):
        profiled = {
            m["id"]: m["profile"] for m in load_machines()["machines"] if m["profile"]
        }
        self.assertEqual(
            profiled,
            {
                "voron-24-350": {"printer": "flying_gantry", "z_motors": 4},
                "voron-trident-350": {"printer": "moving_bed", "z_motors": 3},
            },
        )

    def test_ids_are_unique_and_sorted(self):
        ids = [machine["id"] for machine in load_machines()["machines"]]
        self.assertEqual(ids, sorted(ids))
        self.assertEqual(len(ids), len(set(ids)))


@skips_without_source
class SourceAgreementTests(unittest.TestCase):
    def test_every_source_record_imports(self):
        document = build_document(DEFAULT_CATALOG, keep_all=True)
        self.assertEqual(len(document["machines"]), len(source_records()))

    def test_counts_match_the_source(self):
        machines = load_machines()["machines"]
        by_status: dict[str, int] = {}
        by_kinematics: dict[str, int] = {}
        for machine in machines:
            by_status[machine["klipper_status"]] = by_status.get(machine["klipper_status"], 0) + 1
            by_kinematics[machine["kinematics"]] = by_kinematics.get(machine["kinematics"], 0) + 1

        self.assertEqual(len(machines), 8)
        self.assertEqual(by_status, {"stock-board-capable": 5, "open": 3})
        self.assertEqual(by_kinematics, {"corexy": 8})
        # The single-Z CoreXY machines are kept: the docks bolt to the frame.
        self.assertEqual(sorted(m["z_motors"] for m in machines), [1, 1, 1, 2, 2, 3, 4, 4])

    def test_the_committed_file_is_exactly_what_the_importer_produces(self):
        expected = render(build_document(DEFAULT_CATALOG))
        actual = MACHINES_FILE.read_text(encoding="utf-8")
        self.assertEqual(actual, expected, "run python tools/import_catalog.py")

    def test_import_is_stable_across_runs(self):
        first = render(build_document(DEFAULT_CATALOG))
        second = render(build_document(DEFAULT_CATALOG))
        self.assertEqual(first, second)
        document = json.loads(first)
        blob = json.dumps(document)
        # Nothing time- or machine-dependent may leak into a committed catalog.
        self.assertNotIn("generated_at", blob)
        self.assertIn("\n", first)
        self.assertTrue(first.endswith("\n"))


class ImporterRuleTests(unittest.TestCase):
    def _record(self, **overrides) -> dict:
        record = {
            "id": "test-machine",
            "maker": "Test Maker",
            "model": "Test Model",
            "kinematics": "corexy",
            "xy_motors": 2,
            "z_motors": 2,
            "build_volume_mm": {"x": 300, "y": 300, "z": 300},
            "klipper_status": "open",
            "revisions": [
                {
                    "id": "stock",
                    "label": "stock",
                    "mainboard": {"id": "b", "mcu": "STM32F407", "flash": "sd"},
                    "pins": {"x_motors": [{"stepper": "PA0"}]},
                }
            ],
            "provenance": {"method": "written by a test", "sources": ["https://example.invalid"]},
        }
        record.update(overrides)
        return record

    def test_a_minimal_record_maps_to_one_flat_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            catalog = Path(tmp)
            (catalog / "test-machine.json").write_text(
                json.dumps(self._record()), encoding="utf-8"
            )
            document = build_document(catalog)
        machine = document["machines"][0]
        self.assertEqual(machine["id"], "test-machine")
        self.assertEqual(machine["mainboards"], ["STM32F407"])
        self.assertTrue(machine["has_pins"])
        self.assertEqual(machine["revision_count"], 1)
        self.assertEqual(machine["provenance_method"], "written by a test")

    def test_a_missing_required_field_is_reported(self):
        record = self._record()
        del record["klipper_status"]
        with tempfile.TemporaryDirectory() as tmp:
            catalog = Path(tmp)
            (catalog / "broken.json").write_text(json.dumps(record), encoding="utf-8")
            with self.assertRaises(CatalogError):
                build_document(catalog)

    def test_duplicate_ids_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            catalog = Path(tmp)
            for name in ("a.json", "b.json"):
                (catalog / name).write_text(json.dumps(self._record()), encoding="utf-8")
            with self.assertRaises(CatalogError):
                build_document(catalog)

    def test_a_missing_catalog_directory_is_reported(self):
        with self.assertRaises(CatalogError):
            build_document(Path("definitely-not-a-catalog"))

    def test_a_machine_a_changer_cannot_fit_is_dropped(self):
        # A bed-slinger has no fixed frame for the dock row.
        bed_slinger = self._record(id="bedslinger", kinematics="cartesian")
        # Eight 40 mm docks need 280 mm of X; this one is narrower.
        narrow = self._record(
            id="narrow", build_volume_mm={"x": 260, "y": 260, "z": 300}
        )
        with tempfile.TemporaryDirectory() as tmp:
            catalog = Path(tmp)
            for record in (bed_slinger, narrow, self._record()):
                (catalog / f"{record['id']}.json").write_text(
                    json.dumps(record), encoding="utf-8"
                )
            kept = build_document(catalog)
            everything = build_document(catalog, keep_all=True)
        self.assertEqual([m["id"] for m in kept["machines"]], ["test-machine"])
        self.assertEqual(len(everything["machines"]), 3)
        self.assertEqual(kept["description"], everything["description"])

    def test_the_limit_is_a_row_of_eight_docks(self):
        at_limit = self._record(
            id="at-limit", build_volume_mm={"x": 280, "y": 250, "z": 300}
        )
        under = self._record(
            id="under", build_volume_mm={"x": 279.5, "y": 300, "z": 300}
        )
        with tempfile.TemporaryDirectory() as tmp:
            catalog = Path(tmp)
            for record in (at_limit, under):
                (catalog / f"{record['id']}.json").write_text(
                    json.dumps(record), encoding="utf-8"
                )
            kept = build_document(catalog)
        self.assertEqual([m["id"] for m in kept["machines"]], ["at-limit"])

    def test_a_row_that_does_not_fit_is_not_imported(self):
        # The eight docks span 280 mm, so 270 mm cannot hold them.
        seven = self._record(
            id="seven", build_volume_mm={"x": 270, "y": 300, "z": 300}
        )
        eight = self._record(
            id="eight", build_volume_mm={"x": 280, "y": 300, "z": 300}
        )
        with tempfile.TemporaryDirectory() as tmp:
            catalog = Path(tmp)
            for record in (seven, eight):
                (catalog / f"{record['id']}.json").write_text(
                    json.dumps(record), encoding="utf-8"
                )
            kept = build_document(catalog)
        self.assertEqual([m["id"] for m in kept["machines"]], ["eight"])

    def test_a_single_z_corexy_is_kept(self):
        single_z = self._record(
            id="single-z", z_motors=1, build_volume_mm={"x": 330, "y": 310, "z": 400}
        )
        with tempfile.TemporaryDirectory() as tmp:
            catalog = Path(tmp)
            (catalog / "single-z.json").write_text(
                json.dumps(single_z), encoding="utf-8"
            )
            kept = build_document(catalog)
        self.assertEqual([m["id"] for m in kept["machines"]], ["single-z"])


if __name__ == "__main__":
    unittest.main()
