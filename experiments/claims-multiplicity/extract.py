"""One line per LOG.md contribution: verdict, p-values, intervals, sources, recording groups.
Reads LOG.md and the linked pages only. python -I extract.py REPO OUT.csv"""
import csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logrows import *

NUM = r"[-+−–±]?\d*[.,]?\d+(?:e-?\d+)?"
BAD = r"(?:not|no|never|nor|cannot|could not|neither|without|fail\w*|less than|below|unsupported)\b[^.;]{0,45}$"
NONE = r"\b(no (new )?(outcome|response|whale|animal) scored|design (only|limit|check)|proposal|tool\b|recount|replay (tool|only)|correction\b|coverage search|credit|crosswalk|index\b|catalog\w*|audit\b|recipe|not testable|power (check|limit)|both tables published|protocol|specification)"
OPEN = r"\b(inconclusive|undetermined|unresolved|undecided|not resolved|unclear|insufficient|not testable|untestable|abstain\w*|too few|no verdict|open\b|cannot (tell|judge|decide|answer|say)|mixed|below (the|its) (floor|minimum)|not enough)"
NEG = r"\b(fail\w*|retire\w*|not (supported|shown|found|confirmed)|no (advantage|gain|improvement|evidence|effect|difference|support|sign|excess)|rejected|refuted|did not|does not|worse\w*|unsupported|lost)\b"
POS = r"\b(pass(es|ed)?|held|holds|hold|support(s|ed)|works?|transfer(s|red)|confirm(s|ed)|surviv(es|ed)|found|shown|kept|promoted?|exceed(s|ed)|beats?|improve[sd]?|replicat(es|ed)|reproduc(es|ed)|persist(s|ed)?|detected|predict(s|ed)|forecasts?|recur(s|red)?|agree[sd]?|remain(s|ed)? (above|positive))\b"


def first(s, n=2):
    return " ".join(re.split(r"(?<=[.!?;])\s+", s.strip())[:n])


def bold(text):
    m = re.search(r"\*\*(.+?)\*\*", text, re.S)
    return clean(m[1]) if m else ""


def hit(pattern, s):
    """A positive word that no negation precedes inside its clause."""
    return any(not re.search(BAD, s[:m.start()], re.I) for m in re.finditer(pattern, s, re.I))


def verdict(r, text):
    d, b = clean(r["dec"]), bold(lead(text))
    head = first(d)
    if r["page"].startswith("theories/failed"):
        return "OPEN" if re.match(r"\W*(inconclusive|undetermined|undecided|open\b)", d, re.I) else "NEG"
    if re.search(NONE, head + " " + b, re.I) or not r["page"].startswith(("theories", "discoveries", "experiments")):
        return "NONE"
    for part in (first(d, 1), b):
        if re.search(OPEN, part, re.I):
            return "OPEN"
        if re.search(NEG, part, re.I):
            return "NEG"
        if hit(POS, part):
            return "POS"
    return "OPEN"


def val(s):
    s = s.replace("−", "-").replace("–", "-").replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def pvals(s):
    """Every stated p-value and shuffle tail between 0 and 1, in order."""
    out = []
    s = s.replace("`", "").replace("*", "").replace(" ", "")
    pat = rf"(?<![\w.])[pP](?:[-\s_]?(?:value|shuffle|perm|time|rot))?\s*(?:=|<|≤|>|≥|of|about|is|was)?\s*(0?\.\d+|0|1(?:\.0+)?|\d(?:\.\d+)?e-\d+)(?![\w%]|\.\d)|(?:tail|tails|rotation tail|shuffle tail)s?(?: of| was| is|:)?\s*(0?\.\d+|1(?:\.0+)?\b|(\d[\d,]*)\s*/\s*(\d[\d,]*))"
    for m in re.finditer(pat, s):
        if m[3]:
            a, b = val(m[3]), val(m[4])
            v = a / b if b and b >= 20 else None
        else:
            v = val(m[1] or m[2])
        if v is not None and 0 <= v <= 1 and not (m[1] in ("0", "1") and "=" not in m[0]):
            out.append(round(v, 6))
    return out


def intervals(s):
    """Stated intervals and whether they exclude no effect (0, or 1 for a ratio)."""
    out = []
    s = s.replace("`", "").replace("*", "")
    for m in re.finditer(rf"[\[(]?\s*({NUM})%?\s*(?:to|,|;|–)\s*({NUM})%?\s*[\])]?", s):
        before = s[max(0, m.start() - 45):m.start()]
        if not re.search(r"95\s?%|\bCI\b|interval", before) and not (m[0].lstrip().startswith(("(", "[")) and re.search(r"[+−-]\s*\d", m[1] + m[2])):
            continue
        a, b = val(m[1]), val(m[2])
        if a is None or b is None or a > b:
            continue
        one = a > 0 and re.search(r"ratio|times|\bHR\b|\bOR\b|hazard|odds", before)
        out.append(int(not (a <= 1 <= b)) if one else int(a > 0 or b < 0))
    return out


# tags and calendar dates of the seven Dominica development dates (16, 24 and 29 April 2014; 2, 19, 26 and 31 March 2015)
EARLY = (r"(?<![\d.,])(?:sw)?(?:1[45]_?)?(?:0(?:61|78|85|90)|1(?:06|14|19))[a-d](?:\d{3})?\b|\bsw(?:1[45]_)?(?:0(?:61|78|85|90)|1(?:06|14|19))\b"
         r"|\b(?:16|24|29) Apr(?:il)?,? 2014|\bApr(?:il)? (?:16|24|29),? 2014|\b(?:2|19|26|31) Mar(?:ch)?,? 2015|\bMar(?:ch)? (?:2|19|26|31),? 2015"
         r"|2014-04-(?:16|24|29)|2015-03-(?:02|19|26|31)")
GROUPS = {
    "early": EARLY,
    "early-words": r"\b(?:[Ss]even|7) (?:\w+[- ]){0,3}(?:development|dates|days)\b|\b[Dd]evelopment (?:dates?|days?|tags?|recordings?|encounters?)\b",
    "early-source": r"\bS01\b|\bS06\b|S19A",
    "later": r"later (S01 |S19A |Dominica |test )?dates?\b|six (later|spent)|F04|sw(091|097|100|115|133|134)[abc]?\b|\b(091|097|100|115|133|134)[abc]\b",
    "sw103a": r"\bs?w?103a\b",
    "may": r"\bS04\b|May 2018|(20|23) May\b|May (20|23)\b|sw14[03][abc]\b",
    "birth": r"\bS05\b|birth (encounter|recording|file|table|day)|8 July 2023",
    "pacific": r"\bS02\b",
}


def main():
    repo, dest = sys.argv[1:3]
    rs = rows(repo)
    tune, check = samples(rs)
    where = {**{i: "tune" for i in tune}, **{i: "check" for i in check}}
    with open(dest, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("n line date owner pr page folder verdict p_first p_row intervals sources groups sample".split())
        for i, r in enumerate(rs):
            t = page(repo, r)
            pe = pvals(clean(r["evid"]))
            pp = pvals(clean(lead(t)))
            srcs = sorted(set(re.findall(r"\bS\d{2,3}[A-Z]?\b", clean(r["src"]) + " " + clean(lead(t)))))
            body = clean(r["src"]) + " " + clean(r["evid"]) + " " + clean(r["ask"]) + " " + clean(t)
            g = [k for k, v in GROUPS.items() if re.search(v, body)]
            w.writerow([i, r["line"], r["date"], r["owner"], r["pr"], r["page"], "/".join(r["page"].split("/")[:2]) if r["page"].startswith("theories") else r["page"].split("/")[0],
                        verdict(r, t), (pe or pp or [""])[0], " ".join(map(str, pe)), " ".join(map(str, intervals(clean(r["evid"])))), " ".join(srcs), " ".join(g), where.get(i, "")])


if __name__ == "__main__":
    main()
