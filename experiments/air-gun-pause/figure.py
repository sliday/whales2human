"""Draws result.svg from the tables in scores/: what the shots did, on a scale where the planted reaction is 1. python3 figure.py, a few seconds."""

import pathlib

import air_gun_pause as g
import replay

W, LEFT, RIGHT, ROW = 760, 330, 30, 30  # px
BLUE, ORANGE = "#0072b2", "#d55e00"

rows = [r for r in replay.read() if r["leak"] <= g.LEAK]
ears, none = ([r for r in rows if len(r["weeks"]) == n] for n in (1, 2))
lines = []
for title, col, kind, planted in (
    ("Delay score", 0, 1, "Planted: 8 ms later after every shot"),
    ("Pause score", 2, 2, "Planted: a pause after one shot in 20"),
):
    heard, deaf, adds = g.items(ears, col), g.items(none, col), g.added(ears, col, kind)
    one = g.a.contrast((1, adds))
    lines.append((title, None, None, None))
    for label, (value, error), color in (
        ("Whales that heard shots, over zero", g.a.contrast((1, heard)), BLUE),
        ("Whales that heard shots, over deaf whales", g.a.contrast((1, heard), (-1, deaf)), BLUE),
        (planted, one, ORANGE),
    ):
        lines.append((label, value / one[0], g.Z * error / one[0], color))
ends = [v + s * e for _, v, e, _ in lines if v is not None for s in (-1, 1)]
low, high = min(-0.5, *ends) - 0.05, max(1.3, *ends) + 0.05
H = 34 + ROW * len(lines) + 40
x = lambda v: LEFT + (W - LEFT - RIGHT) * (v - low) / (high - low)
out = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif" font-size="13" fill="#222">',
    f'<rect width="{W}" height="{H}" fill="#fff"/>',
]
for v, name in ((0, "nothing"), (1, "the planted reaction")):
    out.append(f'<path d="M{x(v):.1f} 26V{H - 40}" stroke="#bbb"/><text x="{x(v):.1f}" y="18" text-anchor="middle" fill="#555">{name}</text>')
for k, (label, value, reach, color) in enumerate(lines):
    y = 34 + ROW * k + ROW / 2
    if value is None:
        out.append(f'<text x="10" y="{y + 4:.0f}" font-weight="bold">{label}</text>')
        continue
    out.append(f'<text x="{LEFT - 14}" y="{y + 4:.0f}" text-anchor="end">{label}</text>')
    out.append(
        f'<path d="M{x(value - reach):.1f} {y:.1f}H{x(value + reach):.1f}" stroke="{color}" stroke-width="2.5"/><circle cx="{x(value):.1f}" cy="{y:.1f}" r="5" fill="{color}"/>'
    )
out.append(
    f'<text x="{(LEFT + W - RIGHT) / 2:.0f}" y="{H - 12}" text-anchor="middle" fill="#555">bars: 2.24 errors to each side, the limit of the rule</text></svg>'
)
pathlib.Path(__file__).with_name("result.svg").write_text("\n".join(out) + "\n")
print("\n".join(f"{label}: {value:+.2f} ± {reach / g.Z:.2f}" for label, value, reach, _ in lines if value is not None))
