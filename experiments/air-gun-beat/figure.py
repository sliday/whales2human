"""Draws beat.svg: the recording whose delay score is the middle one of all. python3 figure.py, a few seconds, from heard.csv.gz alone."""

import pathlib

import numpy as np

import air_gun_beat as a
import replay

W, H, LEFT, RIGHT, TOP, BOTTOM, HIGH = 760, 270, 58, 14, 34, 46, 1.2  # px, and s at the top of the scale

rows = replay.heard(replay.HERE)
scores = [a.react(r["tc"], r["shots"], r["period"]) for r in rows]
known = [k for k, s in enumerate(scores) if s]
middle = sorted(known, key=lambda k: scores[k][0])[len(known) // 2]
r, clicks = rows[middle], rows[middle]["tc"]
x = lambda t: LEFT + (W - LEFT - RIGHT) * t / 64
y = lambda s: H - BOTTOM - (H - TOP - BOTTOM) * min(s, HIGH) / HIGH
out = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif" font-size="13" fill="#222">',
    f'<rect width="{W}" height="{H}" fill="#fff"/>',
]
for s in (0, 0.5, 1.0):
    out.append(f'<path d="M{LEFT} {y(s):.1f}H{W - RIGHT}" stroke="#ddd"/><text x="{LEFT - 8}" y="{y(s) + 4:.1f}" text-anchor="end">{s:g} s</text>')
for t in range(0, 61, 10):
    out.append(f'<text x="{x(t):.1f}" y="{H - BOTTOM + 18}" text-anchor="middle">{t}</text>')
out.append(f'<text x="{(LEFT + W - RIGHT) / 2:.0f}" y="{H - 8}" text-anchor="middle">seconds in the recording</text>')
for s in r["shots"]:
    out.append(f'<path d="M{x(s):.1f} {TOP - 8}V{H - BOTTOM}" stroke="#d55e00" stroke-width="2"/>')
out.append(f'<text x="{x(r["shots"][0]) + 5:.1f}" y="{TOP - 12}" fill="#d55e00">air-gun shots</text>')
gaps = np.diff(clicks)
for t, g in zip(clicks, gaps):
    mark = f'<circle cx="{x(t):.1f}" cy="{y(g):.1f}" r="2.6" fill="#0072b2"/>'
    out.append(mark if g <= HIGH else f'<path d="M{x(t):.1f} {y(HIGH):.1f}l-4 7h8z" fill="#0072b2"/>')
out.append(f'<text x="{W - RIGHT}" y="{TOP - 12}" text-anchor="end" fill="#0072b2">each dot is a click, its height the time to the next</text></svg>')
pathlib.Path(replay.HERE / "beat.svg").write_text("\n".join(out) + "\n")
print(
    f"{r['station']} {r['day']}, {len(clicks)} clicks, {len(r['shots'])} shots every {r['period']:.1f} s, score {scores[middle][0]:+.4f}, {sum(gaps > HIGH)} above the scale"
)
