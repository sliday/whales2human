"""Second program for turning sideways, no shared code: runs of 25 clicks, heading and pitch of the file, ranks. Usage: check_side.py clall.txt S06_DIR S06_NEW_DIR"""
import pathlib

t = pathlib.Path(__file__).with_name("check.py").read_text()
a = "step = np.degrees(np.arccos(np.clip((e[1:] * e[:-1]).sum(1), -1, 1)))"
assert a in t
side = "az = np.arctan2(e[:, 1], e[:, 0]); step = np.degrees(np.abs((np.diff(az) + np.pi) % (2 * np.pi) - np.pi)) * np.sqrt(1 - np.clip(e[1:, 2], -1, 1) ** 2)"
up = "step = np.degrees(np.abs(np.diff(np.arcsin(np.clip(e[:, 2], -1, 1)))))"
for word, new in (("sideways", side), ("up and down", up)):
    print(word)
    exec(compile(t.replace(a, new), "check.py", "exec"), {"__name__": "check"})
