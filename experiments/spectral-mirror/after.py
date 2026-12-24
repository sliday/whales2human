"""python3 -I after.py OUT   Attacks chosen after the 2022-23 score, so exploratory."""
import re, sys
from pathlib import Path
code = Path(__file__).with_name("score.py").read_text().split('if __name__=="__main__":')[0]; exec(code)
f = F["spectrum"]; R = load("Remote"); T = triples(R)
def line(label, T, f=f):
    e = summary(T, f, draws=1999); print(f"{label:52s} n {len(T):3d} {e[0]:+.3f} [{e[1]:+.3f}, {e[2]:+.3f}] p {reversal(T, f, 999):.3f}", flush=True)
line("score", T)
print("echo of A inside B2")
for w in (.5, 1, 2, 3): line(f"  B2 at least {w} s after A", [t for t in T if t["w2"] >= w])
line("  both waits at least 2 s", [t for t in T if min(t["w1"], t["w2"]) >= 2])
print("choice of sequences: whole recordings played backwards")
line("  backwards", triples({k: [dict(c, t=-c["end"], end=-c["t"]) for c in v] for k, v in R.items()}))
print("loudness and pulse interval")
A = [c for v in R.values() for c in v if c["rel"] and c["snr"] >= 10]
def without(key):
    m = np.mean([key(c) for c in A]); g = lambda c: np.array([1, key(c) - m, (key(c) - m) ** 2]); b = np.linalg.lstsq(np.array([g(c) for c in A]), np.array([c["s"] for c in A]), rcond=None)[0]
    return lambda c: c["s"] - g(c) @ b
line("  loudness itself", T, lambda c: np.array([c["snr"]])); line("  spectrum, loudness regressed out", T, without(lambda c: c["snr"])); line("  spectrum, interval regressed out", T, without(lambda c: c["ipi"]))
print("callers and rhythm")
for same, diff in ((.03, .1), (.02, .1), (.05, .2), (.05, .4)): line(f"  B within {same} ms, A at least {diff} ms away", triples(R, same=same, diff=diff))
line("  B1 and B2 with equal click counts", [t for t in T if t["b1"]["n"] == t["b2"]["n"]])
free = lambda c, r: not any(d is not c and d["t"] < c["end"] + .1 and d["end"] > c["t"] - .1 for d in R[r])
line("  no marked overlap on any of the three", [t for t in T if all(free(t[q], t["rec"]) for q in ("b1", "a", "b2"))])
print("this coda of A, or that voice in general")
U = []
for t in T:
    c = [x["s"] for x in R[t["rec"]] if x["rel"] and x["snr"] >= 10 and abs(x["ipi"] - t["a"]["ipi"]) <= .05 and abs(x["t"] - t["a"]["t"]) > 30]
    if c: U.append((t, dict(t, a=dict(t["a"], s=np.mean(c, 0)))))
line("  the coda heard", [u[0] for u in U]); line("  mean of that voice more than 30 s away", [u[1] for u in U])
print("strong cases")
num, den, _ = parts(T, f); o = np.argsort(-num); print("  moved toward A in %.3f of cases" % (num > 0).mean())
for k in (1, 3, 5, 10): q = np.setdiff1d(np.arange(len(T)), o[:k]); print(f"  without the {k} strongest {num[q].sum() / den[q].sum():+.3f}")
q = np.setdiff1d(np.arange(len(T)), np.r_[o[:5], o[-5:]]); print(f"  without the 5 strongest either way {num[q].sum() / den[q].sum():+.3f}")
print("nothing heard in between: B1, B2 with no other voice between them, A = nearest other voice outside")
for side in ("before B1", "after B2"):
    V = []
    for rec, v in R.items():
        v = sorted((c for c in v if c["rel"] and c["snr"] >= 10), key=lambda c: c["t"])
        for p, q in zip(v, v[1:]):
            if abs(p["ipi"] - q["ipi"]) > .05 or not 0 < q["t"] - p["end"] <= 30: continue
            o = [c for c in v if min(abs(c["ipi"] - p["ipi"]), abs(c["ipi"] - q["ipi"])) >= .1 and (0 <= p["t"] - c["end"] <= 15 if side == "before B1" else 0 <= c["t"] - q["end"] <= 15)]
            if o: V.append(dict(rec=rec, enc=re.sub(r"[a-z]$", "", rec), b1=p, a=o[-1] if side == "before B1" else o[0], b2=q, w1=1, w2=1, k=1))
    e = summary(V, f, False, 1999); print(f"  A {side:10s} n {len(V)} {e[0]:+.3f} [{e[1]:+.3f}, {e[2]:+.3f}]")
