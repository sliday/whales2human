"""T-1045. Export small decision tables from raw replay JSON outside the checkout."""
from collections import Counter
import csv
import hashlib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from missed_inputs import DEV, OLD, manifest, report
from missed_scores import forecast, read

PARENT = "66dc8c3d290f0980b163528942b17bbab0702723dfb10e6cafa7f5e75417f1d3"


def support(r):
    ws = r["witness"].values()
    hits = [x for x in ws if x.get("hit")]
    return dict(align=sum(x["n"] == 1 for x in ws),
                confirm=len(hits),
                false=len({d for x in ws for d in x.get("false", [])}),
                tight=int(any(abs(x["hit"]-x["expected"]) <= 50 and x["cc"] >= .70
                              for x in hits)),
                physical=int(any(x.get("nominal") == "111111" for x in hits)))


def tables(result, sample, files, trials, controls, witnesses):
    key = dict(sample=sample, file=result["file"][:-5], view=result["side"])
    rows, count = result["rows"], Counter(result["counts"])
    status = Counter(r["status"] for r in rows)
    assert count["extensions"] == count["short_or_irregular"]+count["edge"]+len(rows)
    assert len(rows) == count["no_A"]+count["reuse"]+count["overlap"]+sum("a" in r for r in rows)
    files.append(dict(**key, peaks=result["primary"][0], paths=count["confirmed paths"],
                      extensions=count["extensions"], edge=count["edge"],
                      short=count["short_or_irregular"], regular=len(rows),
                      noA=count["no_A"], reuse=count["reuse"], overlap=count["overlap"],
                      missing=status["missing"], early=status["early"], order=status["order"],
                      ok=status["ok"], pauses=sum("repair" in r for r in rows)))
    for r in rows:
        pair = "a" in r
        if not pair and "repair" not in r:
            continue
        k = dict(**key, t=r["t"])
        h = r.get("hits", [])
        miss = h[0]["missing"] if h else []
        ordered = pair and all(i < j for i, j in zip(r["ahist"][-1], r["hist"][-1]))
        restored = r.get("repair") == "restored"
        nxt = r.get("next_a")
        trials.append(dict(**k, b=r["b"], m=r["m"], gap=r["gap"], status=r["status"],
                           a=r.get("a", ""), cue=r["ahist"][-1][0] if pair else "",
                           base=r.get("base", ""), flag=r.get("flag", ""),
                           own=r.get("own", ""), loud=r.get("loud", ""),
                           stable=int(ordered and not r["uneven"]),
                           repair=r.get("repair", ""), triples=len(h),
                           shifted=sum(n > 0 for n in r.get("displaced", [])),
                           first=h[0]["tri"][0]-r["t"] if h else "",
                           mic=miss[0]+1 if len(miss) == 1 else "",
                           ratio=round(r["ratio"], 4) if "ratio" in r else "",
                           shift=r.get("shift", ""), byA=int(restored and r["by_a"]),
                           **(support(r) if restored else dict.fromkeys(
                               ["align", "confirm", "false", "tight", "physical"], ""))))
        if not h:
            continue
        for name, w in r["witness"].items():
            witnesses.append(dict(**k, tri=" ".join(map(str, h[0]["tri"])),
                                  cc=" ".join(f"{v:.4f}" for v in h[0]["cc"]),
                                  nextA=" ".join(map(str, nxt or [])), mic=name,
                                  alignments=w["n"], expected=w.get("expected", ""),
                                  anchors=" ".join(map(str, w.get("anchors", []))),
                                  near=" ".join(map(str, w.get("near", []))),
                                  veto=" ".join(map(str, w.get("veto", []))),
                                  hit=w.get("hit") or "", false=len(w.get("false", [])),
                                  false_ms=" ".join(map(str, w.get("false", []))),
                                  corr=round(w["cc"], 4) if "cc" in w else "",
                                  margin=round(w["margin"], 4) if "margin" in w else "",
                                  fits=w.get("nominal", ""), grid=w.get("settings", ""),
                                  min_ms=w.get("min_shift", "")))
    for r in result["controls"]:
        controls.append(dict(**key, t=r["t"], target=r["target"][0], skip=int(r["doubled"]),
                             exact=int(r["target"] == r["proposed"]),
                             wrong=int(bool(r["proposed"]) and r["target"] != r["proposed"]),
                             erased=int(bool(r["erased"])), **support(r)))
        del controls[-1]["physical"]  # no geometry test on the positive controls


def parent(root, trials):
    """Test all raw decisions in the five parent files against the pinned trial table."""
    source = root/"path-profile.csv"
    if hashlib.sha256(source.read_bytes()).hexdigest() != PARENT:
        raise ValueError("Expected path-profile.csv from 9492c54")
    computed = {(r["file"], r["t"]): r for r in trials
                if r["sample"] != "new" and r["view"] == "A" and r["a"] != ""}
    with source.open(newline="") as f:
        rows = list(csv.DictReader(f))
    original_test = []
    for v in rows:
        key = v["file"][:-5], int(v["a1_b"])
        r = computed.pop(key, None)
        gap, m = int(v["gap"] or 0), int(v["median"])
        if v["split"] == "reserve":
            issued = dict(file=key[0], date=key[0][:10], m=m, gap=gap, status=v["status"],
                          base=round(10*float(v["base"])), flag=int(v["flag"]),
                          own=int(v["own"]), loud=int(v["loud"]), repair="", first="",
                          stable=int(v["ordered"] == "1" and v["uneven"] == "0"))
            original_test.append(issued | (r or {}))
        if r is None:
            assert v["file"] not in DEV+OLD and v["split"] == "reserve" and 5*gap < 8*m
            continue
        for old, new in [("a1_a", "cue"), ("path_a", "a"), ("path_b", "b"),
                         ("flag", "flag"), ("own", "own"), ("loud", "loud")]:
            assert int(v[old]) == r[new], (key, new)
        assert (gap, m, v["status"], 10*float(v["base"])) == (
            r["gap"], r["m"], r["status"], r["base"]), key
        if r["status"] == "ok":
            assert int(v["alternative"]) == (r["first"] or gap), key
    assert not computed
    print("Parent comparisons agree. Input rows", len(rows))
    print("Parent reserve. Only the files with pauses were reprocessed from audio.")
    forecast(original_test)


def main(root):
    files, trials, controls, witnesses = [], [], [], []
    if not __debug__:
        raise RuntimeError("Run without -O to enable all checks")
    hashes = manifest()
    expected = {f"{name}.{side}.json" for name in hashes for side in "AB"}
    actual = {p.name for p in (root/"checks").glob("*.flac.[AB].json")}
    if expected != actual:
        raise ValueError("Check missing or unexpected reports "+str(expected ^ actual))
    for name, digest in sorted(hashes.items()):
        sample = "dev" if name in DEV else "old" if name in OLD else "new"
        for side in "AB":
            tables(report(root, name, digest, side), sample, files, trials, controls, witnesses)
    parent(root, trials)
    out = root/"summary"
    out.mkdir(exist_ok=True)
    for stem, items in zip(["files", "trials", "controls", "witnesses"],
                           [files, trials, controls, witnesses]):
        with (out/("missed-"+stem+".csv")).open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(items[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(items)
        print(stem, len(items))


if __name__ == "__main__":
    if sys.argv[2:] == ["--parent-only"]:
        if not __debug__:
            raise RuntimeError("Run without -O to enable all checks")
        parent(Path(sys.argv[1]), list(read(HERE, "trials")))
    else:
        main(Path(sys.argv[1]))
