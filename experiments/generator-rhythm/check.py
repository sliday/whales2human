"""check.py FILE.hdf5 result.json  Rhythm or speed? See plan.md. Needs numpy and h5py."""
import h5py, io, json, pickle, sys
import numpy as np
class Safe(pickle.Unpickler):
    ok = {("numpy.core.multiarray", "_reconstruct"), ("numpy", "ndarray"), ("numpy", "dtype"), ("numpy.core.numeric", "_frombuffer")}
    def find_class(self, m, n):
        if (m, n) not in self.ok: raise pickle.UnpicklingError((m, n))
        return super().find_class(m, n)
f = h5py.File(sys.argv[1]); g = f[list(f)[0]]; T = g["axis0"][:]; bits = list(g["axis1"][:]); V = Safe(io.BytesIO(g["block0_values"][0].tobytes())).load(); V = np.asarray(V, object)
if V.shape == (40, 6): V = V.T
print("table", V.shape, "units", bits, "sounds per cell", len(V[1, 0])); ti = np.where(T > -1)[0]; t = T[ti]; N, KS = 2500, range(3, 11); FS = 32000
rng = np.random.default_rng(20261223); W = np.vstack([np.ones(N), [np.bincount(rng.integers(0, N, N), minlength=N) for _ in range(1000)]]).astype(float)   # row 0 = the data itself
out = {}
for bit in range(5):
    cells = V[bits.index(bit)]; n = np.array([[len(p) for p in cells[i]] for i in ti]); out[bit] = {}
    for k in KS:
        M, S, Q, D, A = [], [], [], [], []; cnt = (n == k).sum(1)
        for j, i in enumerate(ti):
            w = n[j] == k; d = np.zeros((N, k - 1))
            if w.any(): d[w] = np.diff(np.array([np.asarray(cells[i][q], float) for q in np.where(w)[0]]) / FS, axis=1)
            sd = d.std(1, ddof=1) if k > 2 else 0 * d[:, 0]; m = d.mean(1); X = W * w; c = np.maximum(X.sum(1), 1)
            B = X @ sd / c; C = X @ (sd / np.where(w, m, 1)) / c; MM = X @ m / c; P2 = np.sqrt(np.maximum(X @ (d ** 2).mean(1) / c - MM ** 2, 0)); BT = np.sqrt(np.maximum(X @ m ** 2 / c - MM ** 2, 0))
            M.append(MM); S.append(B); Q.append(C); A.append(P2); D.append(BT)
        good = cnt >= 30
        if good.sum() < 5: out[bit][k] = dict(settings=int(good.sum())); continue
        tt, ww = t[good], cnt[good].astype(float); z = tt - (ww @ tt) / ww.sum(); sl = lambda Y: (ww * z) @ np.array(Y)[good] / (ww * z * z).sum()
        r = dict(settings=int(good.sum()), first_n=int(cnt[good][0]), last_n=int(cnt[good][-1]))
        for name, Y in dict(mean_gap_ms=M, A_pooled_ms=A, B_within_ms=S, C_relative=Q, between_codas_ms=D).items():
            u = 1000 if name.endswith("ms") else 1; s = sl(Y) * u; Yg = np.array(Y)[good][:, 0] * u; r[name] = dict(slope=float(s[0]), lo=float(np.percentile(s[1:], 2.5)), hi=float(np.percentile(s[1:], 97.5)), first=float(Yg[0]), last=float(Yg[-1]))
        out[bit][k] = r
json.dump(out, open(sys.argv[2], "w"), indent=1)
for bit in out:
    R = {k: r for k, r in out[bit].items() if "B_within_ms" in r}; print(f"\nunit {bit}: click numbers counted {len(R)}")
    for name in ("mean_gap_ms", "A_pooled_ms", "B_within_ms", "C_relative", "between_codas_ms"):
        dn = sum(r[name]["hi"] < 0 for r in R.values()); up = sum(r[name]["lo"] > 0 for r in R.values()); print(f"  {name:17} falls {dn}, rises {up}, unclear {len(R) - dn - up} | " + " ".join(f"{k}:{r[name]['first']:.3g}>{r[name]['last']:.3g}" for k, r in R.items()))
print("\nunit 1 counts", {k: (r.get("first_n"), r.get("last_n"), r["settings"]) for k, r in out[1].items()})
