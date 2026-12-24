"""After the score, from the second review by @solucas1: the 13 points of Figure 3 of Schakner et al. 2014 against the study's own table.
python3 -I figure3.py S1.docx

POINTS were read off the published image (doi:10.1371/journal.pone.0109079.g003, 3281 pixels wide) by us, with the grid lines as scale.
One pixel is 4 km. @solucas1 had read them first, and we had seen those numbers. All agree within 8 km."""
import importlib.util, os, sys
sp = importlib.util.spec_from_file_location('spread', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spread.py'))
S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
POINTS = [160, 1305, 733, 1164, 968, 1141, 1466, 875, 1310, 1305, 1415, 1818, 1603]

S.check(sys.argv[1], 'S1.docx'); pos, hits = S.supplement(sys.argv[1]); M = S.Map(pos); G = set(S.GULF)
H = [sorted(hits[y] & G) for y in range(1998, 2011)]; d = M.away(H[0]); far = [max(d[s] for s in h) for h in H]; seen = set()
print('year: point in Figure 3, farthest robbed station in the table (km), ratio, stations robbed for the first time')
for y, p, f, h in zip(range(1998, 2011), POINTS, far, H):
    print(f'  {y}: {p:5d} {f:5.0f}  {p / f:.2f}  {len(set(h) - seen)}'); seen |= set(h)
for name, v in (('points of Figure 3', POINTS), ('farthest robbed station of each year', far)):
    b, r2, t, _ = S.line(range(13), v); se = b / t
    print(f'{name}: slope {b:.1f} km a year, r2 {r2:.2f}, 1.96 standard errors {1.96 * se:.1f}, 95% by t {2.201 * se:.1f}')
print(f'farthest of all 73 stations from the 1998 place: {max(d[s] for s in G):.0f} km')
