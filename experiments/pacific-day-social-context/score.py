#!/usr/bin/env python3
"""Exploratory survey-day association; exact site/date, not individual or group join."""
import argparse
import collections
import csv
import datetime
import hashlib
import math
from pathlib import Path
import numpy as np
import openpyxl

S02 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
SOC = "fd472b30eee14d22a395edcbbb54eeb005d8d93c4ff5d4474bd292694dae9d6c"

def digest(path, expected):
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != expected:
        raise ValueError(f"input SHA-256 mismatch: {path.name}")

def number(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None

def records(coda_path, social_path):
    digest(coda_path, S02)
    digest(social_path, SOC)
    acoustic = collections.defaultdict(list)
    with coda_path.open(encoding="utf-8-sig", newline="") as file:
        for r in csv.DictReader(file):
            if r["loc"] != "GAL":
                continue
            try:
                date = datetime.date.fromisoformat(r["date"])
            except ValueError:
                continue
            acoustic[date].append(r)
    sheet = openpyxl.load_workbook(social_path, read_only=True, data_only=True)["Consolidated"]
    rows = sheet.iter_rows(values_only=True)
    header = next(rows)
    behavior = {}
    for row in rows:
        r = dict(zip(header,row))
        if r["Area"] != 1:
            continue
        date = r["Date"].date()
        if date in behavior:
            raise ValueError("duplicate exact GAL survey date")
        behavior[date] = r
    dates = sorted(set(acoustic)&set(behavior))
    print("GAL acoustic days",len(acoustic),"visual survey days",len(behavior),"candidate matches",len(dates))
    reasons = collections.Counter()
    eligible = []
    for day in dates:
        group = acoustic[day]
        if len({r["grpvar"] for r in group}) != 1:
            reasons["repertoire"] += 1
            continue
        clan = {r["clan_name"] for r in group if r["clan_name"] not in ("", "NA", "#N/A")}
        if len(clan) != 1 or any(r["clan_name"] in ("","NA","#N/A") for r in group):
            reasons["clan"] += 1
            continue
        types = []
        for r in group:
            clicks = number(r["nclicks"]); typ = number(r["coda_type"])
            if clicks is not None and 3<=clicks<=10 and typ is not None:
                types.append(typ)
        n = len(types)
        if n < 25:
            reasons["too few types"] += 1
            continue
        b = behavior[day]
        g, cv, y = (number(b[k]) for k in ("GrSize","CV","Best_SOC"))
        if g is None or g <= 0 or cv is None or not 0 <= cv < .35:
            reasons["size/precision"] += 1
            continue
        if y is None or not 0 <= y <= 1:
            reasons["social fraction"] += 1
            continue
        counts = collections.Counter(types)
        diversity = 1 - sum(k*(k-1) for k in counts.values())/(n*(n-1))
        eligible.append((day.year, next(iter(clan)), math.log(g), cv, math.log(n), diversity, y))
    print("dropped (first failure)",dict(reasons))
    print("eligible",len(eligible),"by year",dict(sorted(collections.Counter(i[0] for i in eligible).items())))
    print("eligible by clan",dict(sorted(collections.Counter(i[1] for i in eligible).items())))
    return eligible

def fit_predict(train, test, x, clans, y, d, adjusted):
    continuous = x if not adjusted else np.column_stack((x, d))
    avg = continuous[train].mean(axis=0)
    std = continuous[train].std(axis=0)
    safe_std = np.where(std>0,std,1.)
    z = (continuous-avg)/safe_std
    z[:,std==0] = 0
    categories = sorted(set(clans[train]))
    onehot = np.column_stack([clans == c for c in categories]).astype(float)
    onehot -= onehot[train].mean(axis=0)
    design = np.column_stack((np.ones(len(y)), onehot,z))
    penalty = np.eye(design.shape[1])*4
    penalty[0,0] = 0
    beta = np.linalg.solve(design[train].T@design[train]+penalty,design[train].T@y[train])
    coeff = float(beta[-1]) if adjusted else 0.
    if adjusted and coeff < 0:
        pred, _ = fit_predict(train,test,x,clans,y,d,False)
        return pred,coeff
    return np.clip(design[test]@beta,0,1),coeff

def evaluate(years,clans,x,y,d):
    results=[]
    for yr in sorted(set(years)):
        test=years==yr;train=~test
        base,_=fit_predict(train,test,x,clans,y,d,False)
        aug,coef=fit_predict(train,test,x,clans,y,d,True)
        results.append((int(yr),int(sum(test)),float(np.mean((base-y[test])**2)),float(np.mean((aug-y[test])**2)),coef))
    b=float(np.mean([r[2] for r in results]));a=float(np.mean([r[3] for r in results]))
    return b,a,results

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("coda_path",type=Path)
    parser.add_argument("social_path",type=Path)
    p=parser.parse_args()
    e=records(p.coda_path,p.social_path)
    if len(e)<30 or len({r[0] for r in e})<4:
        print("ABSTAIN: insufficient eligible date/year support");return
    years=np.array([r[0] for r in e]); clans=np.array([r[1] for r in e])
    x=np.array([r[2:5] for r in e]); d=np.array([r[5] for r in e]); y=np.array([r[6] for r in e])
    b,a,rows=evaluate(years,clans,x,y,d)
    print("year n baseline_MSE augmented_MSE unconstrained_D_coefficient")
    for row in rows:
        print("%d %d %.8f %.8f %+.8f"%row)
    gain=(b-a)/b
    wins=sum(r[3]<r[2] for r in rows)
    print(f"equal-year baseline={b:.8f} augmented={a:.8f} relative_gain={gain:.6%} wins={wins}/{len(rows)}")
    blocks=[np.where((years==yr)&(clans==c))[0] for yr,c in sorted(set(zip(years,clans)))]
    print("permutation movable days",sum(len(idx) for idx in blocks if len(idx)>1),"of",len(e))
    rng=np.random.default_rng(1043); null=[]
    for _ in range(199):
        dp=d.copy()
        for idx in blocks:
            dp[idx]=rng.permutation(d[idx])
        nb,na,_=evaluate(years,clans,x,y,dp)
        null.append(nb-na)
    ge=sum(x>=b-a-1e-14 for x in null)
    pval=(ge+1)/200
    print(f"shuffles at least observed={ge}/199 corrected_p={pval:.3f}")
    print("PASS" if gain>=.05 and wins>=len(rows)-1 and pval<=.05 else "NOT SUPPORTED")
if __name__=="__main__":
    main()
