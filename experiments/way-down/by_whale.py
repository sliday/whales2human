"""After review: who makes the calls behind the two contrasts? Usage: python3 -I by_whale.py S19A.csv S06_DIR S06_NEW_DIR"""
import importlib.util
import pathlib

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
R, _ = s.load()
print("60 to 250 m, calls going down (5R1 of all) and going up (5R1 of all)")
for w in sorted({r[1] for r in R}):
    a, b = ([r[2] == "5R1" for r in R if r[1] == w and 60 < r[3] < 250 and r[6] == k] for k in ("down", "up"))
    if a or b:
        print(f"   {w}: {sum(a)} of {len(a)}, {sum(b)} of {len(b)}")
users = {r[1] for r in R if r[2] == "5R1" and 60 < r[3] < 250 and r[6] == "down"}
u = [r for r in R if r[1] in users and 60 < r[3] < 250]
for name, who in (("whales that make 5R1 there going down", users), ("the same without ATWOOD", users - {"ATWOOD"})):
    v = [r for r in u if r[1] in who]
    print(f"{name}: down {sum(r[2] == '5R1' for r in v if r[6] == 'down')} of {sum(r[6] == 'down' for r in v)}, up {sum(r[2] == '5R1' for r in v if r[6] == 'up')} of {sum(r[6] == 'up' for r in v)}")
print("sinking faster than .3 m/s below 5 m with the nose less than 45 degrees down (5R1 of all), whales with five calls of 5R1 or more")
import collections
many = {k for k, n in collections.Counter(r[1] for r in R if r[2] == "5R1").items() if n >= 5}
for w in sorted(many):
    v = [r[2] == "5R1" for r in R if r[1] == w and r[3] > 5 and r[5] > .3 and -45 <= r[4] < 21]
    if v:
        print(f"   {w}: {sum(v)} of {len(v)}")
