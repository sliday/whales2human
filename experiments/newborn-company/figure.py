"""Reads the solid points of Figure 2a (strength) off the author's PDF of Gero and colleagues 2013.

    pdftoppm -r 600 -gray -f 5 -l 5 -x 760 -y 520 -W 3720 -H 800 gero2013.pdf pan
    python3 -I figure.py pan-05.pgm      # order: Fingers, Pinchy, Mysterio (1995/96, 2005..2010), Quasimodo, Scar
"""
import sys

head = open(sys.argv[1], "rb").read().split(b"\n", 3)
W, H = map(int, head[1].split())
dark = [[head[3][y * W + x] < 128 for x in range(W)] for y in range(H)]
frame = [y for y in range(H) if sum(dark[y]) > .8 * W]
top = [y for y in frame if y < H / 2]
low = [y for y in frame if y > H / 2]
y3, y0 = sum(top) / len(top), sum(low) / len(low)          # the lines at 3.0 and 0
R = 11
disc = [(i, j) for i in range(-R, R + 1) for j in range(-R, R + 1) if i * i + j * j <= R * R]
spots = []
for y in range(R, H - R):
    for x in range(R, W - R):
        if dark[y][x] and all(dark[y + i][x + j] for i, j in disc):
            for s in spots:
                if abs(s[0][0] - x) < 25 and abs(s[0][1] - y) < 25:
                    s.append((x, y))
                    break
            else:
                spots.append([(x, y)])
for s in sorted(spots):
    print(round(sum(p[0] for p in s) / len(s)), f"{3 * (y0 - sum(p[1] for p in s) / len(s)) / (y0 - y3):.2f}")
