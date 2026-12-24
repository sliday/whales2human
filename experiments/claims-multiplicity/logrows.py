"""Parse the Contributions table of LOG.md and the page each row links to."""
import os, random, re

HEAD = "| Date | ID | Owner | PR |"


def rows(repo):
    lines = open(os.path.join(repo, "LOG.md"), encoding="utf-8").read().split("\n")
    i = next(i for i, l in enumerate(lines) if l.startswith(HEAD))
    out = []
    for no, l in enumerate(lines[i + 2:], i + 3):
        if not re.match(r"\| 20\d\d-", l):
            continue
        c = [x.strip() for x in re.split(r"(?<!\\)\|", l)[1:-1]]
        m = re.search(r"\]\(((?:theories|discoveries|experiments|tools|proposals|explorations)/[^)#]+)", c[1])
        link = m[1] if m else (re.search(r"\]\(([^)#]+\.md)", c[1]) or [None, ""])[1]
        pr = re.findall(r"/pull/(\d+)", c[3])
        out.append(dict(line=no, date=c[0], id=re.sub(r"\]\([^)]*\)", "", c[1]).replace("[", ""), owner=c[2], pr=int(pr[0]) if pr else 0,
                        ask=c[4], evid=c[5], dec=c[6], src=c[7], page=link))
    return out


def page(repo, r):
    p = os.path.join(repo, r["page"])
    return open(p, encoding="utf-8").read() if r["page"] and os.path.isfile(p) else ""


def lead(text):
    """Title and first paragraphs of a page, up to its second heading."""
    parts = re.split(r"(?m)^#{1,3} ", text)
    return ("".join(parts[1:2])).strip()


def clean(s):
    return re.sub(r"\s+", " ", re.sub(r"\]\([^)]*\)", "", s).replace("[", ""))


def samples(rs):
    """The tuning sample (seed 1, 60) and the fresh check sample (seed 2, 100), as positions."""
    tune = random.Random(1).sample(range(len(rs)), 60)
    rest = [i for i in range(len(rs)) if i not in set(tune)]
    return tune, random.Random(2).sample(rest, 100)
