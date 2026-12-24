"""Independent two-band replay of the T-1968 sw061b ending-profile analysis."""
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

FS = 120_000
CLIPS = [i for i in range(1204, 1423) if i != 1390]
LINES = set(range(2, 220))
BANDS = ((4_000, 12_000), (16_000, 32_000))


def rows_from_csv(path):
    out = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            if r["Tag"] != "sw061b":
                continue
            n = int(float(r["nClicks"] or 0))
            ts = [float(r["TsTo"])]
            for j in range(1, 41):
                if len(ts) >= n:
                    break
                gap = float(r[f"ICI{j}"] or 0)
                if gap <= 0:
                    break
                ts.append(ts[-1] + gap)
            complete = n <= 40 and len(ts) == n
            end = ts[-1] if complete else ts[-1]
            out.append({"line": line, "rec": r["REC"], "whale": int(float(r["Whale"])),
                        "role": r["Focal"], "n": n, "t": np.asarray(ts),
                        "complete": complete, "start": ts[0], "end": end,
                        "duration": float(r["Duration"] or 0)})
    # Published 30 s activity grouping, ordered by start then row.
    reach = None
    cluster = -1
    for c in sorted(out, key=lambda z: (z["start"], z["line"])):
        if reach is None or c["start"] > reach + 30.0:
            cluster += 1
            reach = c["end"]
        else:
            reach = max(reach, c["end"])
        c["cluster"] = cluster
    return out


def join(rows):
    sub = [r for r in rows if r["line"] in LINES]
    recs = list(dict.fromkeys(r["rec"] for r in sorted(sub, key=lambda x: x["line"])))
    ordered = []
    for rec in recs:
        ordered.extend(sorted((r for r in sub if r["rec"] == rec),
                              key=lambda x: (x["whale"], x["line"])))
    if len(ordered) != 218:
        raise ValueError(f"expected 218 mapped S19A rows, got {len(ordered)}")
    return list(zip(CLIPS, ordered))


def verify_inputs(s07, manifest):
    pairs = [line.split() for line in manifest.read_text(encoding="utf-8").splitlines() if line.strip()]
    expected = {Path(name).name: digest for digest, name in pairs if name.startswith("S07/")}
    if set(expected) != {f"{i}.wav" for i in range(1204, 1423)}:
        raise ValueError("manifest does not list the 219 expected WAVs")
    for name, digest in expected.items():
        p = s07 / name
        if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(f"S07 hash mismatch: {name}")
    return len(expected)


def lag_m1(w):
    n = len(w)
    h = np.hanning(n)
    a, b = w[:, 0] * h, w[:, 1] * h
    up = 32
    cc = np.fft.irfft(np.conj(np.fft.rfft(a, 2*n)) * np.fft.rfft(b, 2*n), 2*n*up) * up
    cc = np.r_[cc[-n*up:], cc[:n*up+1]]
    lags = np.arange(-n*up, n*up+1) / up / FS * 1e6
    ix = np.flatnonzero(np.abs(lags) <= 40.0)
    norm = np.sqrt((a @ a) * (b @ b))
    if not norm:
        return None
    vals = np.abs(cc[ix] / norm)
    best = min(range(len(ix)), key=lambda j: (-vals[j], abs(lags[ix[j]]), lags[ix[j]]))
    return float(lags[ix[best]]), float(vals[best]), best in (0, len(ix)-1)


def profile(z, p):
    v = z[p-240:p+960, 0]
    ac = np.correlate(v, v, "full")[1199+240:1199+600]
    a = ac.reshape(30, 12).max(axis=1)
    a -= a.mean()
    n = np.linalg.norm(a)
    if n == 0:
        return None
    return a / n


def extract(c, x, alltimes, owner):
    if not c["complete"] or c["n"] < 4:
        return None, "short"
    broad = butter(4, [2_000, 45_000], fs=FS, btype="bandpass", output="sos")
    band_sos = [butter(4, list(b), fs=FS, btype="bandpass", output="sos") for b in BANDS]
    records = []
    for t in c["t"][[0, 1, -2, -1]]:
        if np.count_nonzero(np.abs(alltimes - t) < .012) != 1:
            return None, "collision"
        k = int(round((t-c["start"]+.5)*FS))
        cut = x[k-720:k+1440]
        if len(cut) != 2160:
            return None, "edge"
        z = sosfiltfilt(broad, cut, axis=0)
        p = 480 + int(np.argmax(np.abs(z[480:961]).sum(axis=1)))
        raw = cut[p-240:p+960]
        if np.max(np.abs(raw)) >= .999:
            return None, "clip"
        pr = profile(z, p)
        if pr is None:
            return None, "flat"
        whole = lag_m1(z[p-60:p+60])
        if whole is None or whole[1] < .70 or whole[2]:
            return None, "broadlag"
        ls = []
        for sos in band_sos:
            y = sosfiltfilt(sos, cut, axis=0)
            got = lag_m1(y[p-60:p+60])
            if got is None or got[1] < .70 or got[2]:
                return None, "bandlag"
            rev = lag_m1(y[p-60:p+60, ::-1])
            if rev is None or abs(rev[0]+got[0]) > 1e-9:
                return None, "reverse-control"
            ls.append(got[0])
        level = float(np.log(np.max(np.abs(z[p]))))
        rms = [float(np.sqrt(np.mean(raw[:, j]**2))) for j in (0, 1)]
        records.append((ls, pr, level, rms))
    return {"line": c["line"], "rec": c["rec"], "cluster": c["cluster"],
            "role": c["role"], "start": c["start"], "end": c["end"],
            "lags": np.asarray([r[0] for r in records]),
            "profiles": np.asarray([r[1] for r in records]),
            "level": float(np.mean([r[2] for r in records[:2]])),
            "opening": np.mean([r[1] for r in records[:2]], axis=0),
            "target": np.mean([r[1] for r in records[2:]], axis=0),
            "rms": np.asarray([r[3] for r in records])}, "ok"


def loss(a, b):
    return float(np.sum((a-b)**2))


def summarize(good):
    # Keep same complete-case target and prior pools in both bands.
    scored = []
    for q in good:
        past = [r for r in good if r["rec"] == q["rec"] and .02 <= q["start"]-r["end"] <= 10.0]
        if len(past) < 2:
            continue
        picks = []
        for b in (0, 1):
            qlag = np.mean(q["lags"][:2, b])
            picked = min(past, key=lambda r: (abs(np.mean(r["lags"][:2, b])-qlag), -r["end"], r["line"]))
            picks.append(picked)
        level_pick = min(past, key=lambda r: (abs(r["level"]-q["level"]), -r["end"], r["line"]))
        single = loss(q["opening"], q["target"])
        scored.append({"q": q, "past": past, "picks": picks, "level": level_pick,
                       "single": single,
                       "bandloss": [loss(.5*q["opening"]+.5*p["opening"], q["target"]) for p in picks],
                       "levelloss": loss(.5*q["opening"]+.5*level_pick["opening"], q["target"])})
    clusters = sorted({x["q"]["cluster"] for x in scored})
    def eqmean(key, omit=None):
        ks = [g for g in clusters if g != omit]
        return float(np.mean([np.mean([x[key] for x in scored if x["q"]["cluster"] == g]) for g in ks]))
    gaps = []
    for x in scored:
        q = x["q"]
        d0 = np.mean(q["lags"][2:, :], axis=0) - np.mean(q["lags"][:2, :], axis=0)
        gaps.append((q["cluster"], float(abs(d0[0]-d0[1])), float(np.mean(abs(q["lags"][:2,0]-q["lags"][:2,1]))),
                     float(np.mean(abs(q["lags"][2:,0]-q["lags"][2:,1]))),
                     int(np.sign(d0[0]) == np.sign(d0[1]) or min(abs(d0)) <= .59)))
    print("band_complete_codas", len(good), "common_targets", len(scored), "clusters", len(clusters))
    for b in (0, 1):
        print("band", BANDS[b], "single", round(eqmean("single"), 9), "bandloss", round(float(np.mean([np.mean([x["bandloss"][b] for x in scored if x["q"]["cluster"]==g]) for g in clusters])),9), "level", round(eqmean("levelloss"),9))
    banderr = [float(np.mean([np.mean([x["bandloss"][b] for x in scored if x["q"]["cluster"]==g]) for g in clusters])) for b in (0,1)]
    single = eqmean("single")
    level = eqmean("levelloss")
    print("gain_pct_vs_single_low_high_level", round(100*(single-banderr[0])/single,3), round(100*(single-banderr[1])/single,3), round(100*(single-level)/single,3))
    print("same_prior", sum(x["picks"][0]["line"] == x["picks"][1]["line"] for x in scored), "of", len(scored))
    med_by_cluster=[float(np.median([g[1] for g in gaps if g[0]==k])) for k in clusters]
    frac_by_cluster=[float(np.mean([g[1] <= .59 for g in gaps if g[0]==k])) for k in clusters]
    print("endpoint_shift_gap_equal_cluster_median", round(float(np.median(med_by_cluster)),4),
          "pooled_within_0.59", sum(g[1] <= .59 for g in gaps), "equal_cluster_fraction_within_0.59", round(float(np.mean(frac_by_cluster)),4),
          "sign_agree_or_near", sum(g[4] for g in gaps), "opposite_sign", sum(g[4]==0 for g in gaps))
    print("open_click_gap_median", round(float(np.median([g[2] for g in gaps])),4), "end_click_gap_median", round(float(np.median([g[3] for g in gaps])),4))
    print("cluster n median_shift_gap within_0.59 same_or_near");
    for g in clusters:
        part=[x for x in gaps if x[0]==g]
        print(g,len(part),round(float(np.median([x[1] for x in part])),4),sum(x[1]<=.59 for x in part),sum(x[4] for x in part))
    print("leave_one_cluster_gain_vs_single_low_high_level")
    for g in clusters:
        s=eqmean("single",g); l=eqmean("levelloss",g)
        es=[float(np.mean([np.mean([x["bandloss"][b] for x in scored if x["q"]["cluster"]==k]) for k in clusters if k!=g])) for b in (0,1)]
        print(g,round(100*(s-es[0])/s,3),round(100*(s-es[1])/s,3),round(100*(s-l)/s,3))
    laggaps=[]; imbalance=[]
    for x in scored:
        q=x["q"]
        d0=np.mean(q["lags"][2:,:],axis=0)-np.mean(q["lags"][:2,:],axis=0)
        laggaps.append(abs(d0[0]-d0[1]))
        rr=20*np.log10(q["rms"][:,0]/q["rms"][:,1])
        imbalance.append(abs(float(np.mean(rr[2:])-np.mean(rr[:2]))))
    from scipy.stats import spearmanr
    rho=float(spearmanr(laggaps,imbalance).statistic) if len(scored)>1 else float("nan")
    print("abs_endpoint_channel_ratio_change_vs_band_shift_gap_spearman",round(rho,4))
    return scored, gaps


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--s07",type=Path,required=True)
    ap.add_argument("--s19a",type=Path,required=True)
    ap.add_argument("--manifest",type=Path,default=Path(__file__).resolve().parents[1]/"stereo-caller-label.sha256")
    a=ap.parse_args()
    print("verified_wavs",verify_inputs(a.s07,a.manifest))
    s19a_hash=hashlib.sha256(a.s19a.read_bytes()).hexdigest()
    if s19a_hash != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("S19A input hash mismatch")
    rows=rows_from_csv(a.s19a)
    pairs=join(rows)
    times=np.concatenate([r["t"] for r in rows])
    good=[]; excluded=Counter()
    for clip,c in pairs:
        x,fs=sf.read(a.s07/f"{clip}.wav",always_2d=True)
        if fs!=FS or x.shape[1]!=2 or abs(len(x)-FS*(1+c["duration"]))>2.5:
            raise ValueError(f"audio header/length mismatch clip {clip} line {c['line']}")
        item,reason=extract(c,x,times,None)
        if item is None: excluded[reason]+=1
        else: good.append(item)
    n1968=sum(1 for q in good if sum(1 for r in good if r["rec"]==q["rec"] and .02<=q["start"]-r["end"]<=10)>=2)
    print("band_complete",len(good),"exclusions",dict(sorted(excluded.items())),"eligible_targets",n1968)
    scored,gaps=summarize(good)
    detail=a.s07.parent/"stereo-band-details.csv"
    with detail.open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(["line","cluster","rec","n_prior","low_prior_line","high_prior_line","level_prior_line",
                    "single","low_loss","high_loss","level_loss","low_shift_us","high_shift_us",
                    "shift_gap_us","opening_gap_us","ending_gap_us","same_sign_or_near","imbalance_change_db"])
        for item in scored:
            q=item["q"]
            d=np.mean(q["lags"][2:,:],axis=0)-np.mean(q["lags"][:2,:],axis=0)
            same_or_near=int(np.sign(d[0])==np.sign(d[1]) or min(abs(d))<=.59)
            rr=20*np.log10(q["rms"][:,0]/q["rms"][:,1])
            w.writerow([q["line"],q["cluster"],q["rec"],len(item["past"]),item["picks"][0]["line"],item["picks"][1]["line"],item["level"]["line"],
                        item["single"],*item["bandloss"],item["levelloss"],d[0],d[1],abs(d[0]-d[1]),
                        float(np.mean(abs(q["lags"][:2,0]-q["lags"][:2,1]))),
                        float(np.mean(abs(q["lags"][2:,0]-q["lags"][2:,1]))),same_or_near,
                        abs(float(np.mean(rr[2:])-np.mean(rr[:2])))])
    print("private_details_written", detail.name)

if __name__=="__main__": main()
