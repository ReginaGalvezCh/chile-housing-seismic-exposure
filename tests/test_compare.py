import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from compare import compare  # noqa: E402


class ComparisonTest(unittest.TestCase):
    def test_multicell_assignment_missing_coverage_and_zero(self):
        units = [
            {"unit_id": "x", "commune": "A", "housing_count": "10"},
            {"unit_id": "y", "commune": "A", "housing_count": "5"},
            {"unit_id": "z", "commune": "A", "housing_count": "0"},
            {"unit_id": "w", "commune": "A", "housing_count": "3"},
        ]
        overlaps = [
            {"unit_id": "x", "cell_id": "high", "area_fraction": "0.6"},
            {"unit_id": "x", "cell_id": "low", "area_fraction": "0.4"},
            {"unit_id": "y", "cell_id": "high", "area_fraction": "0.4"},
            {"unit_id": "z", "cell_id": "low", "area_fraction": "1.0"},
            {"unit_id": "w", "cell_id": "missing", "area_fraction": "1.0"},
        ]
        cells = [{"cell_id": "high", "mmi": "7.0"}, {"cell_id": "low", "mmi": "6.9"},
                 {"cell_id": "missing", "mmi": ""}]
        totals, assignments = compare(units, overlaps, cells)
        self.assertEqual(totals["A"], {"published": 18, "covered": 10, "exposed": 10,
                                        "units": 4, "covered_units": 2})
        self.assertEqual([row[2] for row in assignments], ["high", None, "low", None])


if __name__ == "__main__":
    unittest.main()
