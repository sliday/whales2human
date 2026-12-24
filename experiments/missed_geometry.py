"""T-1045. Necessary straight-ray checks only. Do not write positions."""
from itertools import product

import numpy as np
import yaml


def geometry(layout, r, i, test):
    # A1 at origin. Subtract its squared travel distance from the other three:
    # P x = (diag(P P') - d²)/2 - d R. Then |x|² = R² for range R >= 0.
    coords = np.array([layout[k]["position_m"] for k in [0, 1, 2, i]])
    p = coords[1:]-coords[0]
    inv = np.linalg.inv(p)
    rows = [*r["hist"], r["new_b"], r["end"]]
    extra = test["anchors"][:4]+[test["hit"], test["anchors"][-1]]
    stamps = np.column_stack((rows, extra))
    shifts = np.array(list(product(range(-7, 8), repeat=3)))
    d = (stamps[:, None, 1:]-stamps[:, None, :1]+50*shifts)*1469/50000
    b = ((p*p).sum(axis=1)-d*d) @ inv.T/2
    v = d @ inv.T
    a = (v*v).sum(axis=2)-1
    h = (b*v).sum(axis=2)
    c = (b*b).sum(axis=2)
    disc = h*h-a*c
    fit = np.zeros_like(disc, dtype=bool)
    for sign in (-1, 1):
        with np.errstate(invalid="ignore", divide="ignore"):
            radius = (h + sign*np.sqrt(disc))/a
            x = b-v*radius[..., None]
            ranges = np.linalg.norm(x[..., None, :]-np.vstack((np.zeros(3), p)), axis=-1)
            want = radius[..., None]+np.pad(d, ((0, 0), (0, 0), (1, 0)))
            fit |= (want.min(axis=2) >= 0) & (abs(want-ranges).max(axis=2) < 1e-4)
    viable = fit.all(axis=0)
    bound = np.linalg.norm(coords[:, None]-coords, axis=-1)*1000/1469
    margin = bound - np.abs(stamps[:, :, None]-stamps[:, None, :])/50
    return dict(nominal="".join(map(str, fit[:, len(shifts)//2].astype(int))),
                settings=int(viable.sum()),
                min_shift=int(abs(shifts[viable]).max(axis=1).min()) if viable.any() else None,
                margin=float(margin[:, *np.triu_indices(4, 1)].min()))


def check(root, records, order, labels):
    channels = yaml.safe_load((root/"channels.yaml").read_bytes())["channels"]
    layout = [channels[i] for i in order]
    for r in records:
        if r.get("repair") != "restored":
            continue
        for i in range(3, 7):
            w = r["witness"][labels[order[i]]]
            if w.get("hit"):
                w.update(geometry(layout, r, i, w))
