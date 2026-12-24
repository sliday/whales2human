"""Build what a reader gets: the plan, the texts it links to and the source notes, all as they stood then.

Usage: python3 -I experiments/text-after-rule/packets.py OUTPUT_FOLDER
Run from the root of a full clone. Every file comes from the commit of the plan's text,
before the result page existed, so no packet can hold the published result.
"""
import csv
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = "experiments/text-after-rule/"
# Two plans gained sections after a score. Their readers get the first commit.
FIRST_VERSION = {"6", "14"}
# Tables the plan starts from by number and not by link.
TABLES = {"6": ["experiments/id-tailgate-costs.csv", "experiments/id-tailgate-member.csv", "experiments/id-tailgate.md",
                "experiments/id-tailgate-plan.md", "experiments/id-tailgate-member-plan.md",
                "experiments/id-tailgate-gallery-plan.md"],
          "14": ["experiments/galapagos-ocean/extensions/dominica/retag_context.csv"]}
ANCHORS = {"S01": "s01-dominica-dialogues", "S19A": "s19a-retagged-deployment", "S06": "s06-depth-and-posture",
           "S429C": "s429c-click-times-of-tagged-sperm-whales", "S160W": "s160w-norway-2019-paired-tags"}


def show(commit, path):
    r = subprocess.run(["git", "show", f"{commit}:{path}"], capture_output=True)
    return r.stdout.decode("utf8", "replace") if r.returncode == 0 else None


def targets(text, path):
    return {os.path.normpath(os.path.join(os.path.dirname(path), t))
            for t in re.findall(r"\]\(([^)#\s]+)", text) if not t.startswith("http")}


def section(sources, anchor):
    """One SOURCES.md entry, found by its GitHub anchor."""
    out, on = [], False
    for line in sources.splitlines():
        if line.startswith("## "):
            slug = re.sub(r"[^a-z0-9 -]", "", line[3:].lower()).replace(" ", "-")
            on = slug == anchor
        if on:
            out.append(line)
    return "\n".join(out)


def main():
    out = Path(sys.argv[1])
    use = {r["rank"] for r in csv.DictReader(open(HERE + "screening.csv")) if r["decision"] == "use"}
    for r in csv.DictReader(open(HERE + "sample.csv")):
        if r["rank"] not in use:
            continue
        commit = r["plan_commit"] if r["rank"] in FIRST_VERSION else r["text_commit"]
        folder = out / f"{int(r['rank']):02d}"
        (folder / "linked").mkdir(parents=True, exist_ok=True)
        plan = show(commit, r["plan"])
        (folder / "plan.md").write_text(plan)
        own = os.path.dirname(r["plan"]) + "/" if os.path.dirname(r["plan"]) != "experiments" else None
        want, texts = set(), {}
        for t in targets(plan, r["plan"]):
            if t.endswith((".csv", ".tsv", ".sha256")):
                want.add(t)
            elif t.endswith(".md") and not t.endswith(("README.md", "SOURCES.md")):
                texts[t] = show(commit, t)
        for t, body in list(texts.items()):           # the plan behind each linked page
            for u in targets(body or "", t):
                if u.endswith(".md") and "plan" in u and u != r["plan"]:
                    texts.setdefault(u, show(commit, u))
        for t in TABLES.get(r["rank"], []):
            if t.endswith(".md"):
                texts[t] = show(commit, t)
            else:
                want.add(t)
        kept = []
        for t, body in sorted(texts.items()):
            if body and t != r["page"]:
                (folder / "linked" / t.replace("/", "__")).write_text(body)
                kept.append(t)
        for t in sorted(want):
            body = show(commit, t)
            if body:
                (folder / "tables").mkdir(exist_ok=True)
                (folder / "tables" / t.replace("/", "__")).write_text(body)
                kept.append(t)
        sources = show(commit, "SOURCES.md")
        named = [k for k in ANCHORS if re.search(rf"\b{k}\b", plan) or ANCHORS[k] in plan]
        if not named:                                 # the plan names its data only through a linked text
            named = [k for k in ANCHORS if any(re.search(rf"\b{k}\b", b or "") for b in texts.values())]
        (folder / "sources.md").write_text("\n\n".join(section(sources, ANCHORS[k]) for k in named))
        print(r["rank"], commit, len(plan.split()), "words | sources", " ".join(named), "|", " ".join(kept))


if __name__ == "__main__":
    main()
