"""Independent stereo calculation from WAV samples with variance and correlation matrices."""
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import soundfile as sf


def main():
    loc = Path(__file__).resolve().parents[1] / "stereo-caller-label.sha256"
    manifest = {int(Path(f).stem): h for h, f in map(str.split, loc.read_text().splitlines()) if f.startswith("S07/")}
    ids = sorted(set(range(1258, 1274)) | set(range(1277, 1285)) | set(range(1336, 1345))
                 | set(range(1349, 1353)) | set(range(1396, 1401)) | set(range(1414, 1419)))
    targets = {}
    for ident in ids:
        path = Path(sys.argv[1], str(ident)+".wav")
        if hashlib.sha256(path.read_bytes()).hexdigest() != manifest[ident]:
            raise ValueError(ident)
        pcm, fs = sf.read(path, dtype="int32")
        assert fs == 120000 and pcm.shape[1] == 2
        x = pcm.astype(float)/2**31
        power = np.einsum("ij,ij->i", x, x)
        b = power[:len(power)//6000*6000].reshape(-1, 6000)
        candidates = b.argmax(1)+6000*np.arange(len(b))
        good = ((b.max(1) >= 12*np.median(b, axis=1)) & (b.max(1) > 0))
        chosen = []
        for t in candidates[good]:
            if 360 <= t <= len(x)-360 and np.max(abs(x[t-360:t+360])) < .999:
                if all(np.std(x[t-120:t+120], axis=0) > 0):
                    chosen.append(t)
        before = len(targets)
        for p, t in zip(chosen, chosen[1:]):
            if not .04 <= (t-p)/fs <= .45:
                continue
            seq = sorted(range(-6, 7), key=lambda d: (abs(d), d))
            channels = [x[p-120:p+120, 0]]+[x[p+d-120:p+d+120, 1] for d in seq]
            if any(z.std() == 0 for z in channels):
                continue
            corr = np.corrcoef(channels)[0, 1:]
            if corr.max() < .6:
                continue
            lag = seq[corr.argmax()]
            e = np.array([(x[t-120:t+120, 0]+x[t+d-120:t+d+120, 1]).var() for d in (0, lag, -lag)])
            if min(e) > 0:
                key = pcm[t-360:t+360].tobytes()
                targets.setdefault(key, (ident, lag, *list(10*np.log10(e[1:]/e[0]))))
        print(ident, len(targets)-before)
    assert len(targets) == 128 and len({v[0] for v in targets.values()}) == 31
    print("delays", Counter(v[1] for v in targets.values()))
    for col in (2, 3):
        gain = [v[col] for v in targets.values()]
        print("min", min(gain), "max", max(gain), "positive", sum(x > 0 for x in gain))
        assert max(map(abs, gain)) < 1


if __name__ == "__main__":
    main()
