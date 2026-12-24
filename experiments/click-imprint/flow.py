"""Read plotted speeds in the Norwegian example. See paths-plan.md."""

import hashlib
import re
import sys

import pymupdf


def profile(page, index):
    drawings = page.get_cdrawings()
    grid = [
        d["rect"]
        for d in drawings
        if (rgb := d.get("color")) and min(rgb) > 0.86 and max(rgb) < 0.88
    ]
    hours = sorted(x for x, y, r, b in grid if 380 < y < 410 and b - y > 120)
    ticks = sorted(y for x, y, r, b in grid if r - x > 240 and 139 <= y <= 213)
    labels = [
        w[4] for w in sorted(page.get_text("words")) if re.fullmatch(r"\d\d:\d\d", w[4])
    ]
    assert labels == [f"{h % 24:02d}:00" for h in range(11, 29)]
    assert len(hours) == 18 and len(ticks) == 4
    trace = drawings[index]
    lines = trace["items"]
    assert trace["color"] == (0, 0, 1) and all(s[0] == "l" for s in lines)
    assert all(s[2] == t[1] for s, t in zip(lines, lines[1:]))
    data = [
        (
            3600 * (x - hours[14]) / (hours[15] - hours[14]),
            3 * (ticks[-1] - y) / (ticks[-1] - ticks[0]),
        )
        for x, y in [lines[0][1], *(s[2] for s in lines)]
    ]
    assert data[0][0] <= 1130 and data[-1][0] >= 1348
    for margin in [0, 3, 60]:
        times, speeds = zip(
            *[(t, v) for t, v in data if 1190 - margin <= t <= 1288 + margin]
        )
        gap = max(b - a for a, b in zip(times, times[1:]))
        print(
            f"page {page.number + 1} margin {margin} s vertices {len(times)} range {min(speeds):.3f} to {max(speeds):.3f} m/s largest gap {gap:.2f} s"
        )


if __name__ == "__main__":
    with open(sys.argv[1], "rb") as f:
        if (
            not __debug__
            or hashlib.file_digest(f, "sha256").hexdigest()
            != "2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19"
        ):
            raise RuntimeError("Need S300F Appendix B and assertions enabled")
    with pymupdf.open(sys.argv[1]) as doc:
        profile(doc[181], 191)
        profile(doc[194], 188)
