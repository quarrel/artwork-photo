import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from check import check_size, check_variants, coverage, size_key, snapshot
from maintain import outputs

from gallery import REGIONS


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_numbering(self):
        base = "birds/avis-alba"
        check_variants("avis-alba", {base + ".webp", base + "-2.webp"})
        for variant in ["-1", "-3", "-02"]:
            with self.assertRaisesRegex(ValueError, "misnumbered"):
                check_variants("avis-alba", {base + ".webp", base + variant + ".webp"})

    def test_wash_does_not_count_and_exception_is_specific(self):
        image = self.root / "test.webp"
        image.write_bytes(b"old")
        geometry = {"cut": [1100, 900], "box": [0, 0, 0.5, 0.5]}
        legacy = size_key(image, geometry)
        self.assertEqual(check_size(image, geometry, legacy, {})[0], 550)
        image.write_bytes(b"new")
        with self.assertRaisesRegex(ValueError, "below 600"):
            check_size(image, geometry, legacy, {})
        check_size(image, geometry, None, {"quality_note": "Reviewed in Spotlight"})

    def test_stale_comparison(self):
        path = self.root / "counts.csv"
        with path.open("w") as f:
            writer = csv.writer(f)
            writer.writerow(["continent", "inventory"])
            writer.writerows((region, "old") for region in REGIONS)
        with self.assertRaisesRegex(ValueError, "Refresh"):
            coverage(path, {"avis-alba"})

    def test_recut_and_stale_sheet(self):
        for directory in ["birds", "gallery"]:
            (self.root / directory).mkdir()
        (self.root / "README.md").write_text("<!-- coverage -->table<!-- /coverage -->")
        for path in [
            "names.json",
            "manifest.json",
            "gallery/paper.webp",
            "birds/test.webp",
            "gallery/asia-02.webp",
        ]:
            (self.root / path).touch()
        before = snapshot(self.root)
        (self.root / "birds/test.webp").write_bytes(b"recut")
        after = snapshot(self.root)
        self.assertNotEqual(before, after)
        (self.root / "gallery/asia-02.webp").unlink()
        self.assertNotEqual(after, snapshot(self.root))
        for name in ["kiosk.png", "paper.webp", "custom-01.webp"]:
            file = Path("gallery") / name
            (self.root / file).touch()
            self.assertNotIn(file, outputs(self.root))
