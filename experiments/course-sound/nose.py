"""T-2659 without the published posture, which drifts in ten files (#2647). See plan.md, last part.

Usage: python3 -B experiments/course-sound/nose.py S06_PY DATA fit|vote
A whale moves along its own length, so the slope of its nose gives its vertical speed (the idea of @sergey-nechaev in #2647, own code).
For each dive the nose is the direction on the tag along which gravity explains the vertical speed best. Its course comes from the raw axes A and M alone.
fit: how good are the noses, and how far is the published heading off? No companions. vote: the frozen test on these courses."""
import sys

import numpy as np

import course_sound as c  # reads the same arguments

DIVE, STEP, LEAST = 20.0, 10, 0.5  # a dive is below 20 m. Speeds over 10 s. A nose must explain half of the vertical speed


def noses(path):
    """per second: depth, course of the nose times cos(pitch) as (north, east); per dive: start, end, share explained, the nose, speed"""
    m = c.s06.loadmat(path, repair=("faults", "end"), variable_names=["A", "M", "p", "fs"])
    n = len(m["p"]) // 10 * 10
    up, field, z = (np.nan_to_num(np.asarray(m[k], float)[:n]).reshape(n // 10, 10, -1).mean(1) for k in ("A", "M", "p"))
    z = z[:, 0]
    up /= np.linalg.norm(up, axis=1)[:, None] + 1e-9
    east = np.cross(up, field)  # the axes of these files run forward, right and up, so east has the other sign than in a right-handed frame
    east /= np.linalg.norm(east, axis=1)[:, None] + 1e-9
    north = np.cross(east, up)
    v, dives = np.full((len(z), 2), np.nan), []
    edge = np.flatnonzero(np.diff(np.r_[0, (z > DIVE).astype(int), 0]))
    for a, b in zip(edge[::2], edge[1::2]):
        if b - a < 300 or z[a:b].max() < 100:
            continue
        k = (b - a - 1) // STEP
        rise = -np.diff(z[a:a + k * STEP + 1:STEP]) / STEP
        tilt = up[a:a + k * STEP].reshape(k, STEP, 3).mean(1)
        speed = np.linalg.lstsq(tilt, rise, rcond=None)[0]
        share = 1 - np.sum((rise - tilt @ speed) ** 2) / np.sum(rise ** 2)
        halves = [np.linalg.lstsq(tilt[s], rise[s], rcond=None)[0] for s in (slice(0, None, 2), slice(1, None, 2))]
        nose = speed / np.linalg.norm(speed)
        dives.append((a, b, share, nose, np.linalg.norm(speed), angle(*halves)))
        if share >= LEAST:
            v[a:b] = np.c_[north[a:b] @ nose, east[a:b] @ nose]
    return z, v, dives


def angle(a, b):
    return np.degrees(np.arccos(np.clip(a @ b / np.linalg.norm(a) / np.linalg.norm(b), -1, 1)))


def motion(folder, made={}):
    """T-1614's records with the course of the nose in place of the published one"""
    out = published(folder)
    for tag, w in out.items():
        z, v, _ = made.setdefault(tag, noses(c.Path(folder) / f"{tag}prh10.mat"))
        w["v"] = v[:len(w["v"])]
    return out


published = c.course.motion

if __name__ == "__main__":
    folder, what = sys.argv[2:4]
    c.setup({})
    if what == "fit":
        old = published(folder)
        for tag, w in old.items():
            z, v, dives = noses(c.Path(folder) / f"{tag}prh10.mat")
            k = len(w["v"])
            a, b = v[:k] @ [1, 1j], w["v"] @ [1, 1j]
            off = np.degrees(np.angle(a * b.conj()))
            deep = (w["depth"] > 100) & np.isfinite(off) & (np.abs(a) > .5) & (np.abs(b) > .5)
            each = [np.degrees(np.angle(np.sum((a * b.conj())[s:e][deep[s:e]]))) for s, e, *_ in dives if deep[s:e].any()]
            print(f"{tag[2:]} {w['name']:8s} {len(dives)} dives, speed {np.median([d[4] for d in dives]):.1f} m/s, share explained {min(d[2] for d in dives):.2f} to {max(d[2] for d in dives):.2f}, "
                  f"odd against even steps {np.median([d[5] for d in dives]):.0f} degrees; published heading off by, dive after dive: " + " ".join(f"{x:+.0f}" for x in each), flush=True)
    else:
        c.course.motion = motion
        c.course.final(folder)
