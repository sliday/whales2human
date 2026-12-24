"""What does the check of again.py give for a company that swims past, if no whale is ever counted twice?    python3 behind.py

Four whales of a company are heard, four others of it an hour later. Every whale has 0.84 m/s of the common course and 0.8 m/s in each direction of its own.
Likeness of the speeds across the line of sight, whales 15 to 90 degrees apart, both within 5 km."""
import numpy as np

rng = np.random.default_rng(0)
for moves in (True, False):
    found = {k: np.zeros(2) for k in ("one recording", "later one behind", "later one ahead")}
    for _ in range(4000):
        way = rng.normal(size=2)
        speed = .84 * way / np.hypot(*way) + rng.normal(size=(8, 2)) * .8
        place = rng.normal(size=2) * 2000 + rng.normal(size=(8, 2)) * 1500

        def heard(t, who):
            x, y = (place[who] + (speed[who] * t if moves else 0)).T
            b = np.arctan2(x, y)
            return b, speed[who][:, 0] * np.cos(b) - speed[who][:, 1] * np.sin(b), np.hypot(x, y) < 5000

        first = heard(0, slice(4))
        for name, other in (("one recording", heard(0, slice(4, 8))), ("later", heard(3600, slice(4, 8)))):
            for i in range(4):
                for j in range(4):
                    turn = (other[0][j] - first[0][i] + np.pi) % (2 * np.pi) - np.pi
                    if first[2][i] and other[2][j] and np.radians(15) <= abs(turn) < np.pi / 2:
                        k = name if name in found else "later one behind" if turn * first[1][i] < 0 else "later one ahead"
                        found[k] += np.cos(turn) * first[1][i] * other[1][j], np.cos(turn) ** 2
    print("the company swims on" if moves else "all stay where they are", " ".join(f" {k} {a / b / (.84 ** 2 / 2 + .8 ** 2):+.2f}" for k, (a, b) in found.items()))
