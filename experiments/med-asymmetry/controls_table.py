"""One row per made-up world from the saved JSON files, written to OUTPUT_FOLDER/controls.tsv.
usage: controls_table.py OUTPUT_FOLDER"""
import json, os, sys
H = os.path.join(sys.argv[1], "controls", "")
A = [f"A{i:02d}" for i in range(1, 12)]; B = [f"B{i:02d}" for i in range(1, 7)]
FIXED = {"C01": "fixed: east 14-cluster 0.60, all others 0.02",
         "C02": "fixed: east 14-cluster 0.60, first east 2-cluster 0.50, all others 0.077"}
SH = ("holds", "reversed", "borderline", "not established", "p<=.02", "p<.10")
WEIGHTED = {"holds": "p<=.02 D>0", "reversed": "p<=.02 D<0"}
head = ["kind", "world", "m_east", "m_west", "rho_east", "rho_west", "note", "sets"]
for s in SH:
    n = s.replace(" ", "_").replace("p<=.02", "p_le_.02").replace("p<.10", "p_lt_.10"); head += [n, "se_" + n]
head += ["mean_D", "median_p", "true_difference", "coverage", "se_coverage", "true_below_interval", "true_above_interval", "mean_width"]
f = lambda x: "" if x is None else f"{x:.6f}"
out = ["\t".join(head)]
for kind, ws in (("primary test", A + B + ["C01", "C02"]), ("interval coverage", ["D01", "D02"]),
                 ("repertoire-weighted (check 8)", ["X_" + w for w in A + B])):
    for w in ws:
        r = json.load(open(H + w + ".json")); p = r["params"]
        row = [kind, r["world"]] + [str(p.get(k, "")) for k in ("me", "mw", "re", "rw")] + [FIXED.get(w, ""), str(r["sets"])]
        for s in SH:
            k = WEIGHTED.get(s, s) if w[0] == "X" else s
            row += [f(r["share"].get(k)), f(r["se"].get(k))] if "share" in r else ["", ""]
        row += [f(r.get("mean_D")), f(r.get("median_p")), f(r.get("true")), f(r.get("coverage")),
                f(r["se"]) if "coverage" in r else "", f(r.get("true_below")), f(r.get("true_above")), f(r.get("mean_width"))]
        out.append("\t".join(row))
open(os.path.join(sys.argv[1], "controls.tsv"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
print(len(out) - 1, "rows written to controls.tsv")
a = [json.load(open(H + w + ".json"))["share"] for w in A]
print(f"control A: largest share of p <= .02 {max(x['p<=.02'] for x in a):.4f} (limit .03), of p < .10 {max(x['p<.10'] for x in a):.4f} (limit .115)")
for w in ("C01", "C02"):
    print(f"control {w}: holds in {json.load(open(H + w + '.json'))['share']['holds']:.4f} (limit .10)")
