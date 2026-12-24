#!/usr/bin/env python3
"""Independent audit of the T-1435 opportunity-weight sensitivity."""
from __future__ import annotations

import hashlib
import re
from fractions import Fraction
from pathlib import Path


TABLE = Path("theories/current/adeon-click-attribution.md")
TABLE_SHA256 = "7f9640dfe1be185e446b1e8dd88abe1059573a7122765c05d16283804769853f"
EXPECTED = [
    ("2018-11-29", 1798, "0.0215"),
    ("2018-12-18", 101897, "0.2073"),
    ("2019-08-26", 86992, "0.1435"),
    ("2019-10-15", 5953, "0.0815"),
    ("2019-10-30", 60928, "0.1918"),
    ("2019-11-05", 17460, "0.1319"),
    ("2020-04-14", 10837, "0.2467"),
    ("2020-06-08", 84081, "0.1283"),
    ("2020-06-15", 25003, "0.1030"),
    ("2019-04-17", 50261, "0.2162"),
    ("2019-04-30", 2123, "0.3247"),
    ("2019-05-01", 2742, "0.1977"),
    ("2020-04-02", 9367, "0.0987"),
    ("2020-04-12", 902, "0.1940"),
    ("2020-05-03", 21662, "0.1082"),
    ("2020-09-28", 8584, "0.2367"),
]


def independent_rows() -> list[tuple[str, int, Fraction]]:
    data = TABLE.read_bytes()
    assert hashlib.sha256(data).hexdigest() == TABLE_SHA256
    found = {}
    # Fixed table columns: date=0, pair total=5, delta=12. This checker does not
    # reuse the primary script's header-driven parser.
    for line in data.decode("utf-8").splitlines():
        parts = [part.strip().replace("`", "") for part in line.split("|")[1:-1]]
        if len(parts) < 13 or not re.fullmatch(r"20\d\d-\d\d-\d\d", parts[0]):
            continue
        pairs = re.fullmatch(r"([\d,]+) \(([\d,]+)/([\d,]+)\)", parts[5])
        if not pairs:
            continue
        total, same, different = (int(value.replace(",", "")) for value in pairs.groups())
        assert same + different == total
        if same and different:
            found[parts[0]] = (total, Fraction(parts[12].replace("+", "")))
    assert len(found) == 16
    for date, n, delta in EXPECTED:
        assert found[date] == (n, Fraction(delta)), (date, found.get(date))
    return [(date, n, Fraction(delta)) for date, n, delta in EXPECTED]


def main() -> None:
    rows = independent_rows()
    total = sum(n for _, n, _ in rows)
    assert total == 490590
    equal = sum((x for _, _, x in rows), Fraction()) / 16
    weighted = sum((n * x for _, n, x in rows), Fraction()) / total
    delta = weighted - equal
    hhi = sum((Fraction(n, total) ** 2 for _, n, _ in rows), Fraction())
    max_row = max(rows, key=lambda row: row[1])
    loo = [(date, (sum((m * x for d, m, x in rows if d != date), Fraction())
                   / (total - n))) for date, n, _ in rows]
    half = Fraction(1, 20000)  # 0.00005 per date-level printed contrast
    diff_half = Fraction(1, 10000)
    assert Fraction(1, 20) < weighted - half
    assert Fraction(1, 20) < min(value for _, value in loo) - half
    assert abs(delta) + diff_half < Fraction(1, 20)
    assert max_row[0] == "2018-12-18"
    print("Independent check passed.")
    print(f"rows={len(rows)} pairs={total} equal={float(equal):.10f} weighted={float(weighted):.10f}")
    print(f"weighted rounding bounds=[{float(weighted-half):.10f}, {float(weighted+half):.10f}]")
    print(f"difference={float(delta):.10f}, difference bounds=[{float(delta-diff_half):.10f}, {float(delta+diff_half):.10f}]")
    print(f"max_weight={max_row[0]}:{max_row[1]/total:.6f}; effective_dates={float(1/hhi):.6f}")
    print(f"leave_one_out=[{float(min(x for _, x in loo)):.10f}, {float(max(x for _, x in loo)):.10f}]")


if __name__ == "__main__":
    main()
