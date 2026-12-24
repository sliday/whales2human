"""[T-93] Source-integrity audit of the Dominica 2005-2012 collection and the
S82R keyed workbook, opened after PR #93 was merged. EXPLORATORY: no plan
preceded these results; the audit was run to close the #93 next step.

PR #93 established that the 2005-2012 DominicaCodas subset cannot test the W01
ending rule because every eligible coda there is <= 10 clicks (a fired trigger is
then a hit by construction). The LOG row for #93 left a next step: "request a
length-matched (>=12 clicks) old-sample test." This script shows that requested
test is structurally impossible on these two releases, and records source-integrity
facts found while proving it.

Run from the repo root:

    python3 -I experiments/t93_source_integrity.py \
        --dc "$D/S01/DominicaCodas.csv" \
        --s82r "$D/S82R/Results.xlsx" \
        --dialogues "$D/S01/sperm-whale-dialogues.csv"

Expected SHA-256 of the inputs is checked before reading (see SOURCES.md S01,
S82R). Sections [2]-[5] and [7] need openpyxl to read the workbook; isolated mode
(-I) hides the user site-packages, so without openpyxl the script prints sections
[1], [6] and a warning, then stops (the same graceful degradation as
ending_2005_2012.py). Install openpyxl, or run without -I, for the full audit.

What it prints (all counts are exact, reproducible):
  [1] DominicaCodas.csv schema cap: only ICI1..ICI9 columns exist, so nClicks
      cannot exceed 10. The 2005-2012 window has zero codas with >= 11 clicks.
      Also: 10 DC rows carry genuine sub-millisecond (<1 ms) inter-click
      intervals (keys 5092, 5111, 5528, 6319, 6371, 6627, 6629, 7497, 8078,
      8305; years 2014: 1, 2015: 8, 2016: 1; zero in 2005-2012). The sub-ms
      warning covers both files, not S82R alone.
  [2] S82R allcodas: 8,878 keyed rows (the sheet dimension A1:CX8889 includes
      10 blank-key rows). The 2005-2012 window also caps at 10 clicks (zero rows
      with >= 11; 2007's maximum is 6, not 10). The 11-54-click codas exist only
      in 2014-2016.
  [3] S82R sub-millisecond artifacts: 48 rows whose nClicks implies an
      inter-click interval below 1 ms. These are physically impossible as real
      click intervals (the W01 opening screen requires >= 15 ms).
  [4] The DC-vs-S82R nClicks mismatches: 26 of 27 have a difference equal to the
      number of sub-ms intervals in S82R (S82R counts them as clicks, DC does
      not). Key 8315 is the exception: it differs by 2 with only one sub-ms gap;
      the other removed gap is 9.55 ms, above the 1 ms threshold, so a 1 ms
      filter does not fully explain it.
  [5] The S82R-only keys (present in S82R, absent from DominicaCodas.csv): 159,
      all >= 11 clicks, all 2014-2016, i.e. exactly the length range the public
      CSV schema cannot represent.
  [6] The dialogue table (the W01 launch source): 11 rows carry sub-ms intervals;
      only sw106a004_30827 (25 clicks) passes the W01 opening screen as released,
      and its 0.907 ms gap sits at 0-based index 17 (ICI18), outside the first
      eight gaps, so the launch hit count is unaffected as released.
  [7] Sensitivity: removing sub-ms gaps from the dialogue table makes five more
      development-date calls eligible (sw085a: 3, sw061b: 2) and adds four hits:
      75/78 within two instead of 71/74. The launch figures hold only for the
      file as released; a sub-ms-filtered pipeline would move them.

Source-independence caveat: the two tables share all 8,719 S01 keys (DC-only: 0),
so they are one collection released twice, not independent sources. The 10-click
cap is a property of these two releases; whether the original field collection
contained longer codas is unknown (the releases may have been filtered during
curation). See the appendix to discoveries/ending-2005-2012.md.
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

EXPECTED_DC_SHA256 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
EXPECTED_S82R_SHA256 = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
EXPECTED_DLG_SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"

OLD_YEARS = set(range(2005, 2013))
MICRO = 1e-3  # sub-millisecond threshold (seconds)


class MissingOpenpyxl(Exception):
    pass


def sha256_of(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_closing():
    """Import closing.py's DATES and opening() instead of copying them, so the
    audit can never drift from the launch pipeline (same run_path trick closing.py
    uses for check_inputs.py)."""
    from runpy import run_path
    closing = run_path(str(Path(__file__).resolve().with_name("closing.py")))
    return closing["DATES"], closing["opening"]


def year_of(raw):
    """Return an int year from a DominicaCodas/S82R Date value, or None."""
    if raw is None:
        return None
    if hasattr(raw, "year"):  # datetime
        return raw.year
    s = str(raw).strip()
    for sep in ("/", "-"):
        if sep in s:
            for part in s.split(sep):
                if part.isdigit() and len(part) == 4:
                    return int(part)
            return None
    if s.isdigit() and len(s) == 4:
        return int(s)
    return None


def load_dc(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_s82r(path):
    """Return (keyed_rows, idx); raise MissingOpenpyxl if openpyxl is unavailable.

    Rows without a codaNUM2018 key are dropped here (10 trailing blank-key rows in
    the current release); they are counted separately in section [2].
    """
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise MissingOpenpyxl(str(exc)) from exc
    wb = load_workbook(path, read_only=True)
    ws = wb["allcodas"]
    rows = ws.iter_rows(values_only=True)
    header = next(rows)
    idx = {name: i for i, name in enumerate(header)}
    keyed = []
    blank = 0
    for vals in rows:
        k = vals[idx["codaNUM2018"]]
        if k in (None, ""):
            blank += 1
            continue
        keyed.append(vals)
    wb.close()
    return keyed, idx, blank


def section1_dc_schema_cap(dc):
    dc_ici_cols = sorted(c for c in dc[0].keys() if c.startswith("ICI"))
    dc_nc = Counter(int(r["nClicks"]) for r in dc)
    dc_old_max = max((int(r["nClicks"]) for r in dc if year_of(r["Date"]) in OLD_YEARS), default=0)
    dc_old_ge11 = sum(1 for r in dc if int(r["nClicks"]) >= 11 and year_of(r["Date"]) in OLD_YEARS)
    print("\n[1] DominicaCodas.csv schema cap")
    print(f"    ICI columns present: {dc_ici_cols[0]}..{dc_ici_cols[-1]} "
          f"({len(dc_ici_cols)} intervals -> max {len(dc_ici_cols)+1} clicks)")
    print(f"    nClicks distribution: {sorted(dc_nc.items())}")
    print(f"    2005-2012 window: max nClicks = {dc_old_max}, rows with >=11 clicks = {dc_old_ge11}")

    # DC sub-ms gaps: genuine values only (0 < gap < 1 ms); the file pads unused
    # ICI columns with literal 0, which must not be counted as sub-ms intervals.
    dc_micro_keys = []
    dc_micro_years = Counter()
    for r in dc:
        vals = []
        for i in range(1, 10):
            v = r.get(f"ICI{i}", "")
            if v in ("", "0"):
                continue
            try:
                vals.append(float(v))
            except ValueError:
                pass
        if any(0 < x < MICRO for x in vals):
            dc_micro_keys.append(r["codaNUM2018"].strip())
            dc_micro_years[str(year_of(r["Date"]))] += 1
    print(f"    DC rows with genuine sub-ms (<1 ms) intervals: {len(dc_micro_keys)}")
    print(f"      keys: {sorted(dc_micro_keys, key=lambda k: int(k) if k.isdigit() else 0)}")
    print(f"      by year: {sorted(dc_micro_years.items(), key=lambda x: (x[0]=='None', x[0]))}")
    print(f"      2005-2012 rows with sub-ms gaps: "
          f"{sum(dc_micro_years.get(str(y), 0) for y in OLD_YEARS)}")


def section2_6_s82r(s82, idx, dc, blank_rows):
    # ---- [2] S82R year cap ------------------------------------------------
    s82_year_max = defaultdict(int)
    s82_year_ge11 = Counter()
    s82_year_total = Counter()
    for v in s82:
        n = v[idx["nClicks"]]
        y = year_of(v[idx["Date"]])
        if n is not None:
            s82_year_total[str(y)] += 1
            s82_year_max[str(y)] = max(s82_year_max[str(y)], int(n))
            if int(n) >= 11:
                s82_year_ge11[str(y)] += 1
    print("\n[2] S82R allcodas: nClicks by year (keyed rows only)")
    print(f"    keyed rows: {len(s82)}; blank-key rows dropped: {blank_rows} "
          f"(sheet dimension includes them)")
    for y in sorted(s82_year_total, key=lambda x: (x == "None", x)):
        print(f"    {y}: max nClicks = {s82_year_max.get(y,0)}, rows >=11 = {s82_year_ge11.get(y,0)}, "
              f"total rows = {s82_year_total[y]}")
    old_max = max((s82_year_max.get(str(y), 0) for y in OLD_YEARS), default=0)
    old_ge11 = sum(s82_year_ge11.get(str(y), 0) for y in OLD_YEARS)
    print(f"    2005-2012 combined: max nClicks = {old_max}, rows >=11 = {old_ge11}")
    print("    (2007's maximum is 6 clicks, not 10; every other old year caps at 10)")

    # ---- [3] S82R sub-millisecond artifacts ---------------------------------
    micro_by_year = Counter()
    micro_vals = []
    micro_rows = 0
    for v in s82:
        n = v[idx["nClicks"]]
        y = year_of(v[idx["Date"]])
        if n is None:
            continue
        has_micro = False
        for i in range(1, int(n) + 1):
            key = f"ICI{i}"
            if key in idx:
                val = v[idx[key]]
                if val is not None and 0 < float(val) < MICRO:
                    micro_vals.append(float(val))
                    has_micro = True
        if has_micro:
            micro_rows += 1
            micro_by_year[str(y)] += 1
    print("\n[3] S82R sub-millisecond (<1 ms) inter-click intervals")
    print(f"    rows with >=1 sub-ms interval: {micro_rows} / {len(s82)} keyed rows")
    print(f"    by year: {sorted(micro_by_year.items(), key=lambda x: (x[0]=='None', x[0]))}")
    if micro_vals:
        print(f"    value range: {min(micro_vals):.2e} .. {max(micro_vals):.2e} s, "
              f"median {median(micro_vals):.2e} s over {len(micro_vals)} intervals")
    old_micro = sum(micro_by_year.get(str(y), 0) for y in OLD_YEARS)
    print(f"    sub-ms rows in 2005-2012: {old_micro}")

    # ---- [4] DC vs S82R nClicks mismatches ----------------------------------
    dc_by_key = {r["codaNUM2018"].strip(): r for r in dc}
    s82_by_key = defaultdict(list)
    for v in s82:
        s82_by_key[str(v[idx["codaNUM2018"]]).strip()].append(v)
    mism = []
    for k, dcr in dc_by_key.items():
        if k in s82_by_key:
            v = s82_by_key[k][0]
            n_dc = int(dcr["nClicks"])
            n_s82 = v[idx["nClicks"]]
            if n_s82 != n_dc:
                mc = 0
                for i in range(1, int(n_s82) + 1):
                    key = f"ICI{i}"
                    if key in idx:
                        val = v[idx[key]]
                        if val is not None and 0 < float(val) < MICRO:
                            mc += 1
                mism.append((k, n_dc, n_s82, mc, year_of(v[idx["Date"]])))
    print("\n[4] DC vs S82R nClicks mismatches (shared codaNUM2018 keys)")
    print(f"    total mismatches: {len(mism)}")
    print(f"    direction (S82R - DC): {sorted(Counter(m[2]-m[1] for m in mism).items())}")
    n_full = sum(1 for m in mism if m[2] - m[1] == m[3])
    print(f"    mismatches where diff == #sub-ms intervals: {n_full} / {len(mism)}")
    print(f"    mismatches with >=1 sub-ms interval in S82R: {sum(1 for m in mism if m[3] > 0)} / {len(mism)}")
    for m in mism:
        if m[2] - m[1] != m[3]:
            print(f"    NOT fully explained by a 1 ms filter: key {m[0]} "
                  f"(DC {m[1]} vs S82R {m[2]}, sub-ms count {m[3]})")
    print(f"    mismatch years: {sorted(Counter(m[4] for m in mism).items(), key=lambda x: (x[0]=='None', x[0]))}")
    shared = len(set(dc_by_key) & set(s82_by_key))
    print(f"    shared keys between the two tables: {shared} (DC-only: {len(set(dc_by_key) - set(s82_by_key))})"
          f" -> one collection released twice, not independent sources")

    # ---- [5] S82R-only keys (missing from DC) --------------------------------
    only_s82 = set(s82_by_key) - set(dc_by_key)
    only_nc = Counter()
    only_years = Counter()
    for k in only_s82:
        for v in s82_by_key[k]:
            n = v[idx["nClicks"]]
            if n is not None:
                only_nc[int(n)] += 1
                only_years[str(year_of(v[idx["Date"]]))] += 1
    print("\n[5] S82R-only keys (present in S82R, absent from DominicaCodas.csv)")
    print(f"    count: {len(only_s82)}")
    print(f"    nClicks distribution: {sorted(only_nc.items())}")
    print(f"    by year: {sorted(only_years.items(), key=lambda x: (x[0]=='None', x[0]))}")


def section6_dialogues(path):
    _, opening = load_closing()
    dlg_micro = 0
    dlg_eligible_micro = 0
    dlg_total = 0
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dlg_total += 1
            n = int(r["nClicks"])
            gaps = [float(r[f"ICI{i}"]) for i in range(1, n)]
            has_micro = any(0 < g < MICRO for g in gaps)
            if has_micro:
                dlg_micro += 1
                if opening(gaps) is not None:
                    dlg_eligible_micro += 1
    print("\n[6] Dialogue table (sperm-whale-dialogues.csv, the W01 launch source)")
    print(f"    total rows: {dlg_total}")
    print(f"    rows with >=1 sub-ms interval: {dlg_micro}")
    print(f"    of those, rows passing the W01 opening screen as released: {dlg_eligible_micro}")
    print("    (the opening screen requires min(first 8 gaps) >= 15 ms, so a sub-ms gap")
    print("     inside the first eight gaps disqualifies the coda as released; the one")
    print("     passing row, sw106a004_30827 (25 clicks), has its 0.907 ms gap at 0-based")
    print("     index 17 (ICI18), outside the first eight, and its trigger fires on a real")
    print("     >=100 ms gap, so the launch hit count is unaffected as released)")


def section7_sensitivity(path):
    """Removing sub-ms gaps from the dialogue table: eligibility and hit sensitivity.

    Mirrors closing.py's numbered_calls pipeline exactly (same opening screen and
    DATES map imported from closing.py, same cross-tag duplicate rule, same
    trigger and hit definition), scored on the development-date tags, as released
    vs with sub-ms gaps removed.
    """
    DATES, opening = load_closing()
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    def run(remove_subms):
        seen = defaultdict(list)
        eligible = issued = hits = 0
        for row, r in enumerate(rows, 2):
            tag = r["REC"][:6]
            if tag not in DATES or int(r["nClicks"]) < 9:
                continue
            gaps = [float(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"]))]
            if remove_subms:
                gaps = [g for g in gaps if not (0 < g < MICRO)]
                if len(gaps) < 8:
                    continue
            day = DATES[tag]
            previous = seen[day, len(gaps)]
            if any(tag != other and max(abs(a - b) for a, b in zip(gaps, old)) < .002
                   for other, old in previous):
                continue
            previous.append((tag, gaps))
            if opening(gaps) is None or max(gaps[:2]) > .23 + 1e-10:
                continue
            gaps = [round(x, 7) for x in gaps]
            if opening(gaps) is None:
                continue
            # trigger and hit identical to closing.py score_calls
            eligible += 1
            k = next((i + 1 for i in range(7, len(gaps)) if gaps[i] >= .100), None)
            if k is not None:
                issued += 1
                hits += len(gaps) - k <= 2
        return eligible, issued, hits

    base = run(False)
    filt = run(True)
    print("\n[7] Sensitivity: sub-ms gaps removed from the dialogue table (development tags)")
    print(f"    as released:      eligible={base[0]}, issued={base[1]}, within-two hits={base[2]} "
          f"({base[2]}/{base[1]})")
    print(f"    sub-ms removed:   eligible={filt[0]}, issued={filt[1]}, within-two hits={filt[2]} "
          f"({filt[2]}/{filt[1]})")
    print(f"    delta: eligible +{filt[0]-base[0]}, issued +{filt[1]-base[1]}, hits +{filt[2]-base[2]}")
    print("    (the maintainer's review asked for this sensitivity: the launch figures")
    print("     hold only for the file as released; a sub-ms-filtered pipeline would move them)")
    # per-tag breakdown of newly eligible calls: re-run both ways and diff the eligible sets
    base_tags = Counter()
    filt_tags = Counter()
    seen_b, seen_f = defaultdict(list), defaultdict(list)
    for row, r in enumerate(rows, 2):
        tag = r["REC"][:6]
        if tag not in DATES or int(r["nClicks"]) < 9:
            continue
        gaps = [float(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"]))]
        for remove_subms, seen, tags in ((False, seen_b, base_tags), (True, seen_f, filt_tags)):
            g = [x for x in gaps if not (0 < x < MICRO)] if remove_subms else gaps
            if len(g) < 8:
                continue
            day = DATES[tag]
            previous = seen[day, len(g)]
            if any(tag != other and max(abs(a - b) for a, b in zip(g, old)) < .002
                   for other, old in previous):
                continue
            previous.append((tag, g))
            if opening(g) is None or max(g[:2]) > .23 + 1e-10:
                continue
            g = [round(x, 7) for x in g]
            if opening(g) is None:
                continue
            tags[tag] += 1
    print("    newly eligible by tag (sub-ms removed vs as released):")
    for tag in sorted(set(filt_tags) | set(base_tags)):
        d = filt_tags.get(tag, 0) - base_tags.get(tag, 0)
        if d:
            print(f"      {tag}: +{d}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dc", required=True, type=Path)
    ap.add_argument("--s82r", required=True, type=Path)
    ap.add_argument("--dialogues", type=Path, default=None)
    args = ap.parse_args()

    if sha256_of(args.dc) != EXPECTED_DC_SHA256:
        raise ValueError("DominicaCodas.csv differs from the release recorded in SOURCES.md")
    if sha256_of(args.s82r) != EXPECTED_S82R_SHA256:
        raise ValueError("S82R Results.xlsx differs from the release recorded in SOURCES.md")
    if args.dialogues is not None:
        actual = sha256_of(args.dialogues)
        print(f"[dialogues SHA-256] {actual}")
        if actual != EXPECTED_DLG_SHA256:
            raise ValueError("sperm-whale-dialogues.csv differs from the release recorded in SOURCES.md")

    dc = load_dc(args.dc)
    section1_dc_schema_cap(dc)
    if args.dialogues is not None:
        section6_dialogues(args.dialogues)
        section7_sensitivity(args.dialogues)

    try:
        s82, idx, blank = load_s82r(args.s82r)
    except MissingOpenpyxl:
        print("\nWARNING: openpyxl is not importable in this interpreter (isolated mode "
              "hides the user site-packages). Sections [2]-[5] need the S82R workbook; "
              "they are skipped. Install openpyxl, or run without -I, to reproduce the "
              "full audit.")
        return
    section2_6_s82r(s82, idx, dc, blank)


if __name__ == "__main__":
    main()