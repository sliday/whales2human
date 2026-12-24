"""List the plans written with the rule at hand and draw one per contributor.

Usage: python3 -I experiments/text-after-rule/sample.py [COMMIT]
Run from the root of a full clone. Standard library only, about half a minute.

The rule "Put the whole method in the text" reached AGENTS.md on main in RULE.
A plan is in the frame if its first commit already contains RULE.
"""
import collections
import csv
import hashlib
import os
import re
import subprocess
import sys

PIN = "bc7f460bc"
RULE = "c05770220"
PAGES = ("theories/failed", "theories/current", "discoveries")
# Sources whose files we hold. A plan must name one of them.
HELD = r"S19A|S429C|S160W|\bS06\b|\bS01\b|S-GOC|S-GOM|clall|prh1[0-9]|DominicaCodas"
# Sources we lack, or raw sound. Neither the plan nor its programs may name one.
LACK = (r"soundfile|\.wav|\.flac|\bS02\b|S185|adeon|ADEON|WhAM|audio file|S04\b|S09|S28|DCLDE|dclde|[Rr]emote|birth"
        r"|PASCAL|CCES|MBARI|AEON|aeon|h5py|torch|S-AZ|[Zz]enodo")
# Pages without a handle fall back to the commit author. Same person, two names:
ALIAS = {"Sirius Ivliev": "siriusfreak", "Anton Ponikarovskii": "ponikarovskii", "Vladislav Lapin": "loglapa",
         "Evgeny Ruban": "ERuban", "Daniil Anisimov": "danissimov"}


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout


def read(pin, paths):
    """Text of many files at one commit, through one git process."""
    asked = "".join(f"{pin}:{p}\n" for p in paths).encode()
    raw = subprocess.run(["git", "cat-file", "--batch"], input=asked, capture_output=True).stdout
    text, at = {}, 0
    for p in paths:
        end = raw.index(b"\n", at)
        size = int(raw[at:end].split()[2])
        text[p] = raw[end + 1:end + 1 + size].decode("utf8", "replace")
        at = end + size + 2
    return text


def programs(plan, tree):
    folder, name = os.path.split(plan)
    if folder != "experiments":
        return [f for f in tree if f.startswith(folder + "/") and f.endswith(".py")]
    stem = re.sub(r"[-_]?plan[-_]?", "", name[:-3])
    snake = stem.replace("-", "_")
    return [f for f in tree if f.endswith(".py")
            and (f in (f"experiments/{snake}.py", f"experiments/{stem}.py") or f.startswith(f"experiments/{stem}/"))]


def main():
    pin = git("rev-parse", sys.argv[1] if len(sys.argv) > 1 else PIN).strip()
    with_rule = set(git("rev-list", "--ancestry-path", f"{RULE}..{pin}").split())
    tree = git("ls-tree", "-r", "--name-only", pin).splitlines()
    first, now = {}, None
    for line in git("log", pin, "--no-renames", "--topo-order", "--diff-filter=A", "--name-only",
                    "--format=@%H %an", "--", "experiments", "theories", "discoveries").splitlines():
        if line.startswith("@"):
            now = line[1:].split(" ", 1)
        elif line:
            first[line] = now
    plans = [f for f in tree if f.startswith("experiments/") and re.search(r"plan[^/]*\.md$", f) and f in first]
    held = [p for p in plans if first[p][0] in with_rule]
    code = {p: programs(p, tree) for p in held}
    pages = [f for f in tree if f.startswith(PAGES) and f.endswith(".md") and "README" not in f]
    text = read(pin, sorted(set(held) | {q for v in code.values() for q in v} | set(pages)))
    links = collections.defaultdict(set)
    for page in pages:
        for target in re.findall(r"\]\(([^)#\s]+)", text[page]):
            if "plan" in target and not target.startswith("http"):
                links[os.path.normpath(os.path.join(os.path.dirname(page), target))].add(page)
    one_page = [p for p in held if len(links[p]) == 1]
    frame = []
    for p in one_page:
        everything = text[p] + "".join(text[q] for q in code[p])
        if not code[p] or not re.search(HELD, text[p]) or re.search(LACK, everything):
            continue
        page = min(links[p])
        handle = re.search(r"@([A-Za-z0-9-]+)", text[page])
        owner = handle.group(1) if handle else first[p][1]
        frame.append((hashlib.sha256(f"{pin}\n{p}".encode()).hexdigest(), ALIAS.get(owner, owner), p, page))
    print(f"{len(plans)} plans, {len(held)} first committed with the rule at hand, {len(one_page)} of them linked "
          f"from one page, {len(frame)} on sources we hold, {len({f[1] for f in frame})} owners", file=sys.stderr)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["rank", "owner", "plan", "page", "plan_commit", "page_commit", "text_commit"])
    seen = {"Danikanik"}
    for _, owner, p, page in sorted(frame):
        if owner in seen:
            continue
        seen.add(owner)
        page_commit = first[page][0]
        # the plan as it stood just before the result page appeared
        before = git("log", "-1", "--format=%H", f"{page_commit}^", "--", p).strip() or first[p][0]
        out.writerow([len(seen) - 1, owner, p, page, first[p][0][:9], page_commit[:9], before[:9]])


if __name__ == "__main__":
    main()
