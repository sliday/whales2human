"""Post-score checks requested on T-1578. Use the three original inputs."""
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation


def geometry(folder, tags):
    for tag in tags:
        motion = loadmat(folder/(tag+'prh10.mat'), squeeze_me=True,
                         variable_names=['Aw', 'head', 'pitch', 'roll'])
        a = motion['Aw']
        h, p, r = (motion[k] for k in ('head', 'pitch', 'roll'))
        valid = np.isfinite(a).all(1) & np.isfinite(h+p+r) & (np.linalg.norm(a, axis=1) > 0)
        h, p, r, a = h[valid], p[valid], r[valid], a[valid]
        medians = []
        for sign in (-1, 1):
            angles = np.column_stack((h, sign*p, r))
            x, y, z = Rotation.from_euler('ZYX', angles).apply(a).T
            # Check the vertical component without using any heading estimate.
            vertical = (np.cos(sign*p)*(np.sin(r)*a[:, 1]+np.cos(r)*a[:, 2])
                        - np.sin(sign*p)*a[:, 0])
            np.testing.assert_allclose(z, vertical, atol=1e-12, rtol=0)
            medians.append(np.median(np.degrees(np.arctan2(np.hypot(x, y), z))))
        print('geometry', tag, len(a), len(valid)-len(a), *(f'{v:.6g}' for v in medians))


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    api = runpy.run_path(str(root/'coda_1219.py'))
    methods = runpy.run_path(str(root/'coda_1578.py'))
    check = runpy.run_path(str(root/'coda_1578_check.py'))
    api['other'] = runpy.run_path(str(root/'coda_1219_check.py'))
    clicks, roles, folder = map(Path, sys.argv[1:])
    data = api['load'](clicks, roles, folder)
    geometry(folder, data)
    # Last decision allowing the entire window, then the review match
    # with one extra 5 s grid step in reserve. See report for the cutoff scan.
    for rule in (17580, 17575):
        print('screen', rule)
        methods['run'](api, data, methods['build'], methods['predict'],
                       methods['rotate'], methods['errors'], screen=rule)
        print('alternate')
        methods['run'](api, data, check['construct'], check['votes'],
                       check['rotate'], check['errors'], screen=rule)
