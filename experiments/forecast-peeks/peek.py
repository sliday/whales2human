"""Does a published forecast change when its future is taken away?

    python3 -I peek.py adapters/NN.py --repo CHECKOUT --data FOLDER [--n 200] [--out FILE]

An adapter imports one merged program unchanged and defines

    load(repo, data)   the tables of that program
    forecasts(T)       every scored forecast: dicts with "id" and "t" (the moment the page names)
    inputs(T, f)       what the program feeds its model for forecast f, computed from T by the
                       program's own functions, as a dict; None if the row is no longer built
    cut(T, f)          T without everything that is not yet known at f["t"] by the page's words
    jolt(T, f)         optional: T with that future changed but still there, for rows that vanish
    back(T, f)         T without the last thing that was known (the control: an input must move)
    plant(T, f)        a number that does look past f["t"], read from T the way the program reads
                       it, for example the time to its next event (second control: it must move)

Up to n forecasts, in the order of SHA-256 of their ids, are rebuilt from the full and from the
cut tables. An input moves if it differs by more than one part in 10^9."""
import argparse, collections, hashlib, importlib.util, json, math, sys, time


def differs(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        a, b = float(a), float(b)
        if math.isnan(a) and math.isnan(b): return False
        return not math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
    return a != b


def moved(a, b):
    return [k for k in sorted(set(a) | set(b)) if k not in a or k not in b or differs(a[k], b[k])]


def run(A, repo, data, n=200, budget=240):
    T = A.load(repo, data); F = A.forecasts(T); start = time.time()
    F = sorted(F, key=lambda f: hashlib.sha256(str(f["id"]).encode()).hexdigest())
    r = dict(scored=len(F), tested=0, vanished=0, moved_rows=0, moved={}, control_rows=0, control_moved=0, planted_moved=0, example=None)
    names = collections.Counter()
    for f in F[:n]:
        full = A.inputs(T, f)
        if full is None: raise SystemExit(f"forecast {f['id']} is not rebuilt from the full tables")
        U = A.cut(T, f); now = A.inputs(U, f)
        if now is None:
            r["vanished"] += 1
            if not hasattr(A, "jolt"): continue
            U = A.jolt(T, f); now = A.inputs(U, f)
            if now is None: continue
        r["tested"] += 1
        m = moved(full, now)
        if m:
            r["moved_rows"] += 1; names.update(m)
            r["example"] = r["example"] or dict(id=str(f["id"]), t=str(f["t"]), **{k: [str(full.get(k)), str(now.get(k))] for k in m[:4]})
        r["planted_moved"] += hasattr(A, "plant") and differs(A.plant(T, f), A.plant(U, f))
        c = A.inputs(A.back(T, f), f)
        r["control_rows"] += 1; r["control_moved"] += c is None or bool(moved(full, c))
        if time.time() - start > budget: break
    r["inputs"] = len(full); r["moved"] = dict(names.most_common()); return r


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("adapter"); a.add_argument("--repo", required=True); a.add_argument("--data", required=True)
    a.add_argument("--n", type=int, default=200); a.add_argument("--out"); a = a.parse_args()
    spec = importlib.util.spec_from_file_location("adapter", a.adapter); A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
    r = run(A, a.repo, a.data, a.n)
    print(json.dumps(r, indent=1, ensure_ascii=False))
    if a.out: open(a.out, "w").write(json.dumps(r, indent=1, ensure_ascii=False) + "\n")
