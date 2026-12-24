"""How pages describe recordings that earlier PRs had already scored. python -I reuse.py REPO TABLE.csv [show]"""
import csv, os, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logrows import *
from extract import GROUPS

USED = r"\b(re-?used?|reusing|spent|already[- ](used|scored|examined|seen|opened|inspected|studied|analy[sz]ed)|previously (used|scored|examined|seen|opened|inspected|analy[sz]ed)|(used|scored|examined|seen|opened|inspected) (before|earlier|already|in other|by other|by earlier|elsewhere)|known dates|not (a )?(new|fresh|untouched|unseen|independent) (date|encounter|recording|evidence|test|data|sample)|no new (dates?|recordings?|encounters?|data)|not untouched)"
FRESH = r"\b(held[- ]?out|holdout|unseen|untouched|fresh|unused|new (dates?|days?|encounters?|recordings?|tags?)|independent (dates?|encounters?|recordings?|test|replication)|out[- ]of[- ]sample|never (used|scored|seen|opened))\b"
FUTURE = r"\b(seek|need|needs|require|requires|next|await|awaits|collect|repeat|verify|recheck|no|not|without|zero|lack\w*|until|before)\W+(\w+\W+){0,5}$"


def main():
    repo, table = sys.argv[1:3]
    rs, X = rows(repo), list(csv.DictReader(open(table)))
    pages = defaultdict(dict)
    for i, r in enumerate(rs):
        x = X[i]
        if x["verdict"] == "NONE" or not x["pr"].isdigit():
            continue
        text = clean(r["ask"]) + ". " + clean(r["evid"]) + ". " + clean(r["dec"]) + ". " + clean(page(repo, r))
        for g in ("later", "sw103a", "may", "birth"):
            if g in x["groups"].split():
                pages[g].setdefault(int(x["pr"]), []).append((i, text))
    listed = {}
    for g, d in pages.items():
        order, c = sorted(d), Counter()
        for k, pr in enumerate(order):
            t = " ".join(y for _, y in d[pr])
            used = any(re.search(GROUPS[g], t[max(0, m.start() - 300):m.end() + 300]) for m in re.finditer(USED, t, re.I))
            near = []
            for m in re.finditer(FRESH, t, re.I):
                a, b = max(0, m.start() - 130), m.end() + 130
                if re.search(GROUPS[g], t[a:b]) and not re.search(FUTURE, t[a:m.start()], re.I) and not re.search(r"\b(one|each|leave|left|leaving)\W+(\w+\W+){0,3}(date|day|recording|tag)?\W*$", t[a:m.start()], re.I):
                    near.append(t[a:b])
            cl = ("both" if near else "says used") if used else ("fresh wording only" if near else "neither")
            c[cl] += k > 0
            if cl == "fresh wording only" and k:
                listed.setdefault(pr, []).append((g, d[pr][0][0], near[:2]))
        print(g, "first PR", order[0], "| later PRs", len(order) - 1, dict(c))
    print("distinct PRs with fresh wording only:", len(listed))
    if len(sys.argv) > 3:
        for pr, z in sorted(listed.items()):
            for g, i, n in z:
                print(f"#{pr} [{i}] {g} {X[i]['page']}")
                for s in n:
                    print("     ", s)


if __name__ == "__main__":
    main()
