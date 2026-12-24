"""Rebuild independent SW tracks with the frozen #1060 listener."""
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
assert sha256((here/'adeon_listener.py').read_bytes()).hexdigest() == (
    'e43937eb6a565e5d13cdb54829a8c938fecc6e3d6b7d77e04c67a82a4a18ab27')
sys.path.insert(0, str(here))
import adeon_listener as al

C = 1494.2


def run(folder, out, unit):
    extra = '--extra' in sys.argv
    manifest = 'id-twoarrays-extra.csv' if extra else 'id-twoarrays.csv'
    with (here/manifest).open() as f:
        hashes = {r[unit]: r[unit+'_sha256'] for r in csv.DictReader(f)}
    events = {}
    out.mkdir(exist_ok=True, parents=True)
    for name in sorted(hashes):
        audio = al.load_flac_4ch(folder/name, hashes[name])
        band, env = al.preprocess_bandpass_env(audio)
        clicks, _ = al.detect_coherent_clicks(band, env)
        events[name] = clicks
        print(name, len(clicks), flush=True)
        del audio, band, env
    if extra:
        cal = dict(L_eff_m={'first': 0.4904, 'second': 0.4931}[unit])
    else:
        cal = al.calibrate_deployment_geometry(
            [c for group in events.values() for c in group], C, strict=False)
        print(unit, cal, flush=True)
        assert cal['passed']
    for name, clicks in events.items():
        raw = al.load_flac_4ch(folder/name, hashes[name])[:, 0].copy()
        phys = al.invert_3d_phys_clicks(clicks, C, cal['L_eff_m'])
        tracks = al.cluster_whales_no_chaining(phys, al.track_whales_3d(phys))
        floor = al.quiet_floor_psd(raw)
        sw = [tr for tr in tracks if al.classify_track_species(raw, floor, tr['ts'])['cls'] == 'SW']
        marks = sorted((float(t), i) for i, tr in enumerate(sw) for t in tr['ts'])
        times = np.array([t for t, _ in marks])
        labels = np.array([i for _, i in marks], dtype=int)
        print(name, 'tracks', len(sw), 'marks', len(marks), flush=True)
        np.savez(out/(Path(name).stem+'.npz'), times=times, labels=labels)


if __name__ == '__main__':
    for key in ('first', 'second'):
        if not {'first', 'second'}.intersection(sys.argv[3:]) or key in sys.argv[3:]:
            run(Path(sys.argv[1]), Path(sys.argv[2]), key)
