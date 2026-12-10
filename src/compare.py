"""Synthetic demonstration of one census-unit-to-ShakeMap-cell assignment."""

import csv
import math
import sys
from collections import defaultdict


THRESHOLD_MMI = 7.0
MIN_COVERED_AREA = 0.999


def rows(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def compare(units, overlaps, cells):
    mmi_by_cell = {}
    for row in cells:
        cell = row["cell_id"]
        if cell in mmi_by_cell:
            raise ValueError(f"duplicate cell: {cell}")
        value = None if row["mmi"] == "" else float(row["mmi"])
        if value is not None and (not math.isfinite(value) or not 0 <= value <= 12):
            raise ValueError(f"invalid MMI: {cell}")
        mmi_by_cell[cell] = value

    intersections = defaultdict(list)
    for row in overlaps:
        unit, cell = row["unit_id"], row["cell_id"]
        fraction = float(row["area_fraction"])
        if cell not in mmi_by_cell or not math.isfinite(fraction) or fraction <= 0 or fraction > 1:
            raise ValueError(f"invalid overlap: {unit}/{cell}")
        if any(existing_cell == cell for existing_cell, _ in intersections[unit]):
            raise ValueError(f"duplicate overlap: {unit}/{cell}")
        intersections[unit].append((cell, fraction))

    totals = defaultdict(lambda: {"published": 0, "covered": 0, "exposed": 0, "units": 0, "covered_units": 0})
    assignments = []
    seen = set()
    for row in units:
        unit, commune = row["unit_id"], row["commune"]
        if not unit or not commune or unit in seen:
            raise ValueError(f"invalid or duplicate unit: {unit}")
        seen.add(unit)
        raw_count = row["housing_count"]
        if not raw_count.isdecimal():
            raise ValueError(f"missing or invalid housing count: {unit}")
        count = int(raw_count)
        result = totals[commune]
        result["units"] += 1
        result["published"] += count
        parts = intersections.get(unit, [])
        total_area = sum(fraction for _, fraction in parts)
        if total_area > 1.000001:
            raise ValueError(f"overlap exceeds unit area: {unit}")
        valid_parts = [(cell, fraction) for cell, fraction in parts if mmi_by_cell[cell] is not None]
        valid_area = sum(fraction for _, fraction in valid_parts)
        cell = None
        if valid_parts and valid_area >= MIN_COVERED_AREA:
            cell = sorted(valid_parts, key=lambda part: (-part[1], part[0]))[0][0]
            result["covered_units"] += 1
            result["covered"] += count
            if mmi_by_cell[cell] >= THRESHOLD_MMI:
                result["exposed"] += count
        assignments.append((unit, commune, cell, count))
    if set(intersections) - seen:
        raise ValueError("overlap references unknown unit")
    return dict(totals), assignments


def percent(numerator, denominator):
    return "n/d" if denominator == 0 else f"{100 * numerator / denominator:.1f}%"


def main(paths):
    if len(paths) != 3:
        raise SystemExit("usage: compare.py units.csv overlaps.csv cells.csv")
    totals, assignments = compare(*(rows(path) for path in paths))
    print("SYNTHETIC DEMO | MMI >= 7.0 | 2024 housing inventory, 2010 shaking")
    print("commune | exposed / assigned | exposed share | housing coverage | unit coverage")
    for commune, result in sorted(totals.items()):
        print(f"{commune} | {result['exposed']} / {result['covered']} | "
              f"{percent(result['exposed'], result['covered'])} | "
              f"{result['covered']} / {result['published']} "
              f"({percent(result['covered'], result['published'])}) | "
              f"{result['covered_units']} / {result['units']}")
    print("assignments (no cell = unknown intensity):")
    for unit, commune, cell, count in assignments:
        print(f"{unit} | {commune} | {cell or 'no cell'} | {count}")


if __name__ == "__main__":
    main(sys.argv[1:])
