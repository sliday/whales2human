"""presence.svg from dates.csv: share of files with a whale on each date read. No arguments, standard library only."""

import csv
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
WIDE, LEFT, HIGH = 5.4, 46, 110  # px a day, left margin, height of a panel
PANELS = ((date(2023, 8, 30), 124), (date(2024, 4, 1), 137))


def main():
    with open(HERE / "dates.csv", newline="", encoding="utf-8") as f:
        rows = {date.fromisoformat(r["date"]): r for r in csv.DictReader(f)}
    width = LEFT + 137 * WIDE + 14
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} 366" font-family="sans-serif" font-size="12" fill="#222">',
        f'<rect width="{width:.0f}" height="366" fill="#fff"/>',
        f'<text x="{LEFT}" y="18" font-size="14" font-weight="bold">Files with a sperm whale click train, by date (%)</text>',
    ]
    for k, (start, days) in enumerate(PANELS):
        low = 40 + HIGH + k * 156
        for share in (0, 50, 100):
            y = low - share / 100 * HIGH
            out.append(f'<path d="M{LEFT} {y}H{LEFT + days * WIDE:.1f}" stroke="#ddd"/>')
            out.append(f'<text x="{LEFT - 6}" y="{y + 4}" text-anchor="end">{share}</text>')
        for n in range(days):
            day = date.fromordinal(start.toordinal() + n)
            x = LEFT + n * WIDE
            if day.day == 1:
                out.append(f'<text x="{x:.1f}" y="{low + 20}">{day:%b %Y}</text>')
            if day not in rows:
                continue
            h = int(rows[day]["files_with_whale"]) / int(rows[day]["files"]) * HIGH
            out.append(f'<rect x="{x:.1f}" y="{low + 2}" width="{WIDE - 1:.1f}" height="4" fill="#999"/>')
            if h:
                out.append(f'<rect x="{x:.1f}" y="{low - h:.1f}" width="{WIDE - 1:.1f}" height="{h:.1f}" fill="#1f6fa8"/>')
    out.append(f'<rect x="{LEFT}" y="348" width="10" height="4" fill="#999"/>')
    out.append(f'<text x="{LEFT + 16}" y="355">date with at least one file read; no mark means not read</text></svg>')
    (HERE / "presence.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
