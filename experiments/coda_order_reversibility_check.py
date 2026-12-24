#!/usr/bin/env python3
"""Blind independent verifier for T-1852: coda order, A-B-A return, and time reversibility.

Implemented strictly from `experiments/coda-order-reversibility-plan.md` and
`experiments/coda-order-reversibility.sha256` without consulting the primary scorer.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import xlrd


# =============================================================================
# Constants & Manifest Verification
# =============================================================================

DEFAULT_SEED = 20261223
DEFAULT_N_SHUF = 1000
DEFAULT_N_REV = 10000
SORT_AUDIT_PERMS = 200
SORT_AUDIT_THRESH = 0.50
MIN_RAW_CODAS = 20
MIN_COLLAPSED_LEN = 8
MIN_SUPPORT_DAYS = 5
MIN_SUPPORT_SYMS = 100
MIN_SUPPORT_TRIPLES = 80

HEBREW_MONTHS = {
    "\u05de\u05e8\u05e5": "03",  # מרץ (March)
    "\u05d0\u05e4\u05e8": "04",  # אפר (April)
    "\u05de\u05d0\u05d9": "05",  # מאי (May)
}

S04_EXCLUDED_SHEETS = {
    # 8 blank-role sheets (#33)
    "sw140b_Coda_7.xls",
    "sw140b_Coda_8.xls",
    "sw140b_Coda_28.xls",
    "sw140b_Coda_30.xls",
    "sw140b_Coda_31.xls",
    "sw140b_Coda_33.xls",
    "sw140b_Coda_36.xls",
    "sw140b_Coda_38.xls",
    # 2 source-uncertain sheets (#33)
    "sw140b_Coda_27.xls",
    "sw143a_Coda_8.xls",
}


def verify_manifest(inputs_dir: Path, manifest_path: Path) -> list[str]:
    """Verify SHA-256 checksums for every file listed in the manifest."""
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")
    entries: list[tuple[str, str]] = []
    with manifest_path.open("r", encoding="utf-8") as fh:
        for raw_line in fh:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(None, 1)
            if len(parts) != 2:
                raise ValueError(f"Malformed manifest line: {line!r}")
            entries.append((parts[0].lower(), parts[1].strip()))

    verified: list[str] = []
    failures: list[str] = []
    for expected_hash, rel_path in entries:
        fpath = inputs_dir / rel_path
        if not fpath.is_file():
            failures.append(f"MISSING: {rel_path}")
            continue
        h = hashlib.sha256()
        with fpath.open("rb") as bf:
            for chunk in iter(lambda: bf.read(1 << 20), b""):
                h.update(chunk)
        actual_hash = h.hexdigest().lower()
        if actual_hash != expected_hash:
            failures.append(
                f"MISMATCH: {rel_path} expected={expected_hash} actual={actual_hash}"
            )
        else:
            verified.append(rel_path)

    if failures:
        raise RuntimeError(
            "SHA-256 verification failed:\n" + "\n".join(failures)
        )
    return verified


# =============================================================================
# Data Representation & Deterministic Alphabets (Section 4.1)
# =============================================================================


@dataclass(frozen=True)
class CodaRecord:
    nclicks: int
    rhythm: tuple[int, str]
    day: str  # ISO YYYY-MM-DD
    meta: dict[str, Any]


@dataclass
class SequenceEntry:
    seq_key: str
    day: str  # Calendar day YYYY-MM-DD (used for whole-day reversal & L1O)
    counts: list[int]
    rhythms: list[tuple[int, str]]


def make_rhythm_det(nclicks: int, icis: list[float]) -> tuple[int, str]:
    """Deterministic rhythm alphabet: span <= 0.35 -> 'E', else 'L{argmax(g)}'."""
    arr = np.asarray(icis, dtype=np.float64)
    mean_g = float(np.mean(arr))
    span = float((np.max(arr) - np.min(arr)) / mean_g)
    if span <= 0.35:
        shape = "E"
    else:
        shape = f"L{int(np.argmax(arr))}"
    return (nclicks, shape)


def validate_icis(nclicks: int, icis: list[float]) -> bool:
    if nclicks < 3 or len(icis) != nclicks - 1:
        return False
    for v in icis:
        if not (math.isfinite(v) and v > 0.0):
            return False
    return True


# =============================================================================
# Archive Parsers
# =============================================================================


def parse_s782m(inputs_dir: Path) -> tuple[list[CodaRecord], dict[str, int]]:
    path = inputs_dir / "S782M" / "mediterranean_codas.csv"
    stats = Counter()
    records: list[CodaRecord] = []
    with path.open("r", newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        for row_idx, row in enumerate(reader):
            stats["total_rows"] += 1
            if row["codacontam"].strip() != "clean":
                stats["dropped_contam"] += 1
                continue
            stats["clean_rows"] += 1
            try:
                nc = int(row["nclicks"].strip())
                codanum = int(row["codanum"].strip())
                yr = int(row["year"].strip())
                mo = int(row["month"].strip())
                dy = int(row["day"].strip())
            except Exception:
                stats["dropped_parse"] += 1
                continue
            if nc < 3:
                stats["dropped_lt3"] += 1
                continue
            icis: list[float] = []
            ok = True
            for k in range(1, nc):
                col = f"ICI{k}"
                if col not in row:
                    ok = False
                    break
                try:
                    icis.append(float(row[col]))
                except Exception:
                    ok = False
                    break
            if not ok or not validate_icis(nc, icis):
                stats["dropped_bad_ici"] += 1
                continue
            day_iso = f"{yr:04d}-{mo:02d}-{dy:02d}"
            records.append(
                CodaRecord(
                    nclicks=nc,
                    rhythm=make_rhythm_det(nc, icis),
                    day=day_iso,
                    meta={
                        "loc": row["loc"].strip(),
                        "file": row["file"].strip(),
                        "codanum": codanum,
                        "dialectname": row["dialectname"].strip(),
                        "row_idx": row_idx,
                    },
                )
            )
            stats["valid_rows"] += 1
    return records, dict(stats)


def read_xlsx_sheet_rows(xlsx_path: Path, sheet_name: str) -> list[list[str]]:
    """Read an .xlsx worksheet using stdlib zipfile + xml.etree.ElementTree."""
    main_ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    rel_ns = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

    with zipfile.ZipFile(xlsx_path, "r") as zf:
        wb_xml = ET.fromstring(zf.read("xl/workbook.xml"))
        rels_xml = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
        rel_map = {el.attrib["Id"]: el.attrib["Target"] for el in rels_xml}

        target: str | None = None
        for sh in wb_xml.findall(f".//{{{main_ns}}}sheet"):
            if sh.attrib.get("name") == sheet_name:
                rid = sh.attrib[f"{{{rel_ns}}}id"]
                t = rel_map[rid].lstrip("/")
                target = t if t.startswith("xl/") else f"xl/{t}"
                break
        if target is None:
            raise ValueError(f"Sheet {sheet_name!r} not found in {xlsx_path}")

        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            sst_xml = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in sst_xml.findall(f"{{{main_ns}}}si"):
                shared_strings.append(
                    "".join(t.text or "" for t in si.iter(f"{{{main_ns}}}t"))
                )

        def ref_to_col_idx(ref: str) -> int:
            idx = 0
            for ch in ref:
                if ch.isalpha():
                    idx = idx * 26 + (ord(ch.upper()) - ord("A") + 1)
                else:
                    break
            return idx - 1

        rows: list[list[str]] = []
        row_tag = f"{{{main_ns}}}row"
        v_tag = f"{{{main_ns}}}v"
        is_tag = f"{{{main_ns}}}is"
        t_tag = f"{{{main_ns}}}t"
        with zf.open(target) as sf:
            for _ev, elem in ET.iterparse(sf, events=("end",)):
                if elem.tag == row_tag:
                    row_cells: dict[int, str] = {}
                    for cell in elem:
                        ref = cell.attrib.get("r", "")
                        if not ref:
                            continue
                        ctype = cell.attrib.get("t", "")
                        v_el = cell.find(v_tag)
                        if ctype == "s" and v_el is not None and v_el.text is not None:
                            val = shared_strings[int(v_el.text)]
                        elif ctype == "inlineStr":
                            is_el = cell.find(is_tag)
                            val = (
                                "".join(x.text or "" for x in is_el.iter(t_tag))
                                if is_el is not None
                                else ""
                            )
                        elif v_el is not None and v_el.text is not None:
                            val = v_el.text
                        else:
                            val = ""
                        row_cells[ref_to_col_idx(ref)] = val
                    if row_cells:
                        width = max(row_cells) + 1
                        rows.append([row_cells.get(i, "") for i in range(width)])
                    elem.clear()
    return rows


def parse_s28v(inputs_dir: Path) -> tuple[list[CodaRecord], dict[str, int]]:
    path = inputs_dir / "S28V" / "rsos211737_si_002.xlsx"
    sheet_rows = read_xlsx_sheet_rows(path, "FULL")
    headers = [h.strip() for h in sheet_rows[0]]
    h_idx = {h: i for i, h in enumerate(headers)}

    def cell(row: list[str], col: str) -> str:
        i = h_idx[col]
        return row[i].strip() if i < len(row) else ""

    stats = Counter()
    records: list[CodaRecord] = []
    for sheet_row_idx, row in enumerate(sheet_rows[1:], start=2):
        stats["total_rows"] += 1
        try:
            yr = int(round(float(cell(row, "Year"))))
            mo = int(round(float(cell(row, "Month"))))
            dy = int(round(float(cell(row, "Day"))))
            nc = int(round(float(cell(row, "NumClicks"))))
        except Exception:
            stats["dropped_parse"] += 1
            continue
        if nc < 3:
            stats["dropped_lt3"] += 1
            continue
        icis: list[float] = []
        ok = True
        for k in range(1, nc):
            col = f"ICI{k}"
            if col not in h_idx:
                ok = False
                break
            sval = cell(row, col)
            if not sval:
                ok = False
                break
            try:
                icis.append(float(sval))
            except Exception:
                ok = False
                break
        if not ok or not validate_icis(nc, icis):
            stats["dropped_bad_ici"] += 1
            continue
        day_iso = f"{yr:04d}-{mo:02d}-{dy:02d}"
        records.append(
            CodaRecord(
                nclicks=nc,
                rhythm=make_rhythm_det(nc, icis),
                day=day_iso,
                meta={
                    "year": yr,
                    "loc": cell(row, "LocName"),
                    "fvunit": cell(row, "FVUnit"),
                    "sgunit": cell(row, "SGUnit"),
                    "rec": cell(row, "REC"),
                    "row_idx": sheet_row_idx,
                },
            )
        )
        stats["valid_rows"] += 1
    return records, dict(stats)


def parse_s03(inputs_dir: Path) -> tuple[list[CodaRecord], dict[str, int]]:
    path = inputs_dir / "S03" / "codasp.galapagos.20260423.csv"
    stats = Counter()
    records: list[CodaRecord] = []
    with path.open("r", newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        ici_cols = [c for c in (reader.fieldnames or []) if re.fullmatch(r"ICI\d+", c)]
        ici_cols.sort(key=lambda c: int(c[3:]))
        for row_idx, row in enumerate(reader):
            stats["total_rows"] += 1
            raw_cnum = row["codanum"].strip()
            m = re.search(r"(\d+)$", raw_cnum)
            if not m:
                stats["dropped_parse"] += 1
                continue
            codanum = int(m.group(1))
            raw_date = row["date"].strip()
            if len(raw_date) != 8 or not raw_date.isdigit():
                stats["dropped_parse"] += 1
                continue
            day_iso = f"{raw_date[0:4]}-{raw_date[4:6]}-{raw_date[6:8]}"

            icis: list[float] = []
            seen_blank = False
            bad = False
            for col in ici_cols:
                sval = row[col].strip()
                if sval == "" or sval.upper() == "NA":
                    seen_blank = True
                    continue
                if seen_blank:
                    bad = True
                    break
                try:
                    v = float(sval)
                except Exception:
                    bad = True
                    break
                if not (math.isfinite(v) and v > 0.0):
                    bad = True
                    break
                icis.append(v)
            nc = len(icis) + 1
            if bad:
                stats["dropped_bad_ici"] += 1
                continue
            if nc < 3:
                stats["dropped_lt3"] += 1
                continue
            records.append(
                CodaRecord(
                    nclicks=nc,
                    rhythm=make_rhythm_det(nc, icis),
                    day=day_iso,
                    meta={"codanum": codanum, "row_idx": row_idx},
                )
            )
            stats["valid_rows"] += 1
    return records, dict(stats)


def parse_s19a_date(raw: str) -> str:
    parts = raw.strip().split("-")
    if len(parts) != 3:
        raise ValueError(f"Unrecognized S19A date: {raw!r}")
    dd, mm_raw, yyyy = parts[0], parts[1], parts[2]
    mm = HEBREW_MONTHS.get(mm_raw, mm_raw)
    return f"{int(yyyy):04d}-{int(mm):02d}-{int(dd):02d}"


def parse_s19a(inputs_dir: Path) -> tuple[list[CodaRecord], dict[str, Any]]:
    path = inputs_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    stats: Counter[str] = Counter()
    raw_rows: list[tuple[int, dict[str, str], str]] = []
    with path.open("r", newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        for row_idx, row in enumerate(reader):
            stats["total_rows"] += 1
            tag = row["Tag"].strip()
            if tag == "sw133b":
                stats["dropped_sw133b"] += 1
                continue
            day_iso = parse_s19a_date(row["Date"])
            raw_rows.append((row_idx, row, day_iso))

    # Select single tag with the most rows per date (14 distinct dates)
    date_tag_counts: dict[str, Counter[str]] = defaultdict(Counter)
    for _idx, row, day_iso in raw_rows:
        date_tag_counts[day_iso][row["Tag"].strip()] += 1

    chosen_tag_by_date: dict[str, str] = {}
    for day_iso in sorted(date_tag_counts):
        counts = date_tag_counts[day_iso]
        # Tie-break deterministically by tag name if counts ever tied
        best_tag = max(counts.keys(), key=lambda t: (counts[t], t))
        chosen_tag_by_date[day_iso] = best_tag

    records: list[CodaRecord] = []
    for row_idx, row, day_iso in raw_rows:
        tag = row["Tag"].strip()
        if chosen_tag_by_date[day_iso] != tag:
            stats["dropped_secondary_tag"] += 1
            continue
        stats["selected_tag_rows"] += 1
        try:
            nc = int(round(float(row["nClicks"].strip())))
            tsto = float(row["TsTo"].strip())
            focal = int(round(float(row["Focal"].strip())))
            whale = row["Whale"].strip()
            rec = row["REC"].strip()
        except Exception:
            stats["dropped_parse"] += 1
            continue
        if nc < 3:
            stats["dropped_lt3"] += 1
            continue
        if nc - 1 > 40:
            stats["dropped_bad_ici"] += 1
            continue
        icis: list[float] = []
        ok = True
        for k in range(1, nc):
            col = f"ICI{k}"
            try:
                icis.append(float(row[col]))
            except Exception:
                ok = False
                break
        if not ok or not validate_icis(nc, icis):
            stats["dropped_bad_ici"] += 1
            continue
        records.append(
            CodaRecord(
                nclicks=nc,
                rhythm=make_rhythm_det(nc, icis),
                day=day_iso,
                meta={
                    "tag": tag,
                    "rec": rec,
                    "tsto": tsto,
                    "focal": focal,
                    "whale": whale,
                    "row_idx": row_idx,
                },
            )
        )
        stats["valid_rows"] += 1

    info = dict(stats)
    info["chosen_tags"] = chosen_tag_by_date
    return records, info


def parse_s04(inputs_dir: Path) -> tuple[list[CodaRecord], dict[str, Any]]:
    s04_dir = inputs_dir / "S04"
    stats: Counter[str] = Counter()
    records: list[CodaRecord] = []
    retained_files: list[str] = []

    expected_first5 = ["Coda size", "Focal", "Intensity [V]", "IPI [ms]", "ToA [sec]"]
    tag_to_day = {
        "sw140a": "2018-05-20",
        "sw140b": "2018-05-20",
        "sw143a": "2018-05-23",
    }

    for fn in sorted(os.listdir(s04_dir)):
        if not fn.endswith(".xls"):
            continue
        stats["total_files"] += 1
        if fn in S04_EXCLUDED_SHEETS:
            stats["excluded_files"] += 1
            continue
        m = re.match(r"^(sw\d+[a-z])_Coda_(\d+)\.xls$", fn)
        if not m:
            raise ValueError(f"Unexpected S04 filename: {fn}")
        tag, clip_num = m.group(1), int(m.group(2))
        day_iso = tag_to_day[tag]

        wb = xlrd.open_workbook(str(s04_dir / fn))
        sh = wb.sheet_by_name("Sheet1")
        first5 = [str(sh.cell_value(0, c)).strip() for c in range(5)]
        if first5 != expected_first5:
            raise ValueError(f"Unexpected S04 headers in {fn}: {first5}")
        retained_files.append(fn)
        stats["retained_files"] += 1

        for r in range(1, sh.nrows):
            cs = sh.cell_value(r, 0)
            if cs == "":
                continue
            stats["total_rows"] += 1
            try:
                nc = int(round(float(cs)))
                foc_raw = sh.cell_value(r, 1)
                if foc_raw == "":
                    stats["dropped_blank_focal"] += 1
                    continue
                focal = int(round(float(foc_raw)))
                clicks = [float(sh.cell_value(r, 4 + k)) for k in range(nc)]
            except Exception:
                stats["dropped_parse"] += 1
                continue
            if nc < 3:
                stats["dropped_lt3"] += 1
                continue
            icis = [clicks[k + 1] - clicks[k] for k in range(nc - 1)]
            if not validate_icis(nc, icis):
                stats["dropped_bad_ici"] += 1
                continue
            records.append(
                CodaRecord(
                    nclicks=nc,
                    rhythm=make_rhythm_det(nc, icis),
                    day=day_iso,
                    meta={
                        "file": fn,
                        "tag": tag,
                        "clip_num": clip_num,
                        "t0": clicks[0],
                        "focal": focal,
                        "row_idx": r,
                    },
                )
            )
            stats["valid_rows"] += 1

    info = dict(stats)
    info["retained_file_list"] = retained_files
    return records, info


# =============================================================================
# Chronological Sort Audit (Section 4.2)
# =============================================================================


@dataclass
class SortAuditResult:
    total_candidates: int
    zero_var_count: int
    retained_count: int
    excluded_count: int
    retained: list[SequenceEntry]
    zero_var_only_rhythm: list[SequenceEntry]
    excluded_details: list[tuple[str, int, float, float, float, float]]
    borderline_details: list[tuple[str, int, float, float, float, float]]
    median_ratio: float


def chronological_sort_audit(
    seqs: list[SequenceEntry],
    n_perms: int = SORT_AUDIT_PERMS,
    thresh: float = SORT_AUDIT_THRESH,
    seed: int = DEFAULT_SEED,
) -> SortAuditResult:
    """Apply T-1459 chronological sort guard to sequences with >= 20 raw codas."""
    # Sort candidate sequences deterministically by seq_key
    cands = sorted(
        [s for s in seqs if len(s.counts) >= MIN_RAW_CODAS],
        key=lambda s: s.seq_key,
    )
    retained: list[SequenceEntry] = []
    zero_var_only: list[SequenceEntry] = []
    excluded_details: list[tuple[str, int, float, float, float, float]] = []
    borderline_details: list[tuple[str, int, float, float, float, float]] = []
    ratios: list[float] = []

    for seq in cands:
        arr = np.asarray(seq.counts, dtype=np.int64)
        n = len(arr)
        if int(arr.max()) == int(arr.min()):
            zero_var_only.append(seq)
            continue
        obs_down = float(np.mean(arr[1:] < arr[:-1]))

        # 200 deterministic permutations with fresh default_rng(20261223) per sequence
        rng = np.random.default_rng(seed)
        shuf_vals = np.empty(n_perms, dtype=np.float64)
        for p in range(n_perms):
            perm = rng.permutation(arr)
            shuf_vals[p] = float(np.mean(perm[1:] < perm[:-1]))
        shuf_down = float(np.mean(shuf_vals))

        # Analytical closed-form E[shuf_down] for cross-check
        cnts = Counter(seq.counts)
        same_pairs = sum(v * (v - 1) for v in cnts.values())
        exact_shuf = (n * (n - 1) - same_pairs) / (2.0 * n * (n - 1))
        ratio = obs_down / shuf_down if shuf_down > 0 else 1.0
        exact_ratio = obs_down / exact_shuf if exact_shuf > 0 else 1.0
        ratios.append(ratio)

        if 0.45 <= ratio <= 0.55 or (ratio < thresh) != (exact_ratio < thresh):
            borderline_details.append(
                (seq.seq_key, n, obs_down, shuf_down, ratio, exact_ratio)
            )
        if ratio < thresh:
            excluded_details.append(
                (seq.seq_key, n, obs_down, shuf_down, ratio, exact_ratio)
            )
        else:
            retained.append(seq)

    return SortAuditResult(
        total_candidates=len(cands),
        zero_var_count=len(zero_var_only),
        retained_count=len(retained),
        excluded_count=len(excluded_details),
        retained=retained,
        zero_var_only_rhythm=zero_var_only,
        excluded_details=excluded_details,
        borderline_details=borderline_details,
        median_ratio=float(np.median(ratios)) if ratios else float("nan"),
    )


# =============================================================================
# Sequence Collapsing & Constrained Block Shuffles (Section 4.3)
# =============================================================================


def collapse_sequence(seq: list[Any], mode: str) -> list[Any]:
    """Collapse raw symbol sequence according to strict_no_pm1, no_repeat, or non_aba_*."""
    if not seq:
        return []
    out = [seq[0]]
    if mode == "strict_no_pm1":
        for x in seq[1:]:
            if abs(x - out[-1]) > 1:
                out.append(x)
    elif mode == "no_repeat":
        for x in seq[1:]:
            if x != out[-1]:
                out.append(x)
    elif mode == "non_aba_strict_no_pm1":
        for x in seq[1:]:
            if abs(x - out[-1]) > 1 and (len(out) < 2 or x != out[-2]):
                out.append(x)
    elif mode == "non_aba_no_repeat":
        for x in seq[1:]:
            if x != out[-1] and (len(out) < 2 or x != out[-2]):
                out.append(x)
    else:
        raise ValueError(f"Unknown collapse mode: {mode}")
    return out


def prepare_collapsed_sequences(
    seqs: list[SequenceEntry],
    alphabet: str,
    mode: str,
    include_zero_var: list[SequenceEntry] | None = None,
) -> list[tuple[str, str, list[Any]]]:
    """Return sorted list of (seq_key, day, collapsed_symbols) meeting length floors."""
    pool = list(seqs)
    if alphabet == "RHYTHM_DET" and include_zero_var:
        pool.extend(include_zero_var)
    pool.sort(key=lambda s: (s.day, s.seq_key))

    out: list[tuple[str, str, list[Any]]] = []
    for entry in pool:
        raw = entry.counts if alphabet == "COUNT" else entry.rhythms
        if len(raw) < MIN_RAW_CODAS:
            continue
        col = collapse_sequence(raw, mode)
        if len(col) >= MIN_COLLAPSED_LEN:
            out.append((entry.seq_key, entry.day, col))
    return out


def block_shuffle_one(
    seq: list[int],
    mode: str,
    block: int,
    rng: np.random.Generator,
) -> list[int]:
    """Constrained block-preserving MCMC shuffle with 12 * n proposed swaps."""
    n = len(seq)
    x = list(seq)
    steps = 12 * n
    if n <= 1 or block <= 1:
        return x

    ii = rng.integers(0, n, size=steps)
    bs = (ii // block) * block
    blen = np.minimum(block, n - bs)
    jj = bs + rng.integers(0, blen)
    ii_list = ii.tolist()
    jj_list = jj.tolist()
    nm1 = n - 1

    if mode == "strict_no_pm1":
        for k in range(steps):
            i = ii_list[k]
            j = jj_list[k]
            if i == j:
                continue
            xi, xj = x[i], x[j]
            if xi == xj:
                continue
            x[i], x[j] = xj, xi
            bad = False
            if i > 0 and -1 <= x[i - 1] - x[i] <= 1:
                bad = True
            elif i < nm1 and -1 <= x[i] - x[i + 1] <= 1:
                bad = True
            elif j > 0 and -1 <= x[j - 1] - x[j] <= 1:
                bad = True
            elif j < nm1 and -1 <= x[j] - x[j + 1] <= 1:
                bad = True
            if bad:
                x[i], x[j] = xi, xj
    elif mode == "no_repeat":
        for k in range(steps):
            i = ii_list[k]
            j = jj_list[k]
            if i == j:
                continue
            xi, xj = x[i], x[j]
            if xi == xj:
                continue
            x[i], x[j] = xj, xi
            bad = False
            if i > 0 and x[i - 1] == x[i]:
                bad = True
            elif i < nm1 and x[i] == x[i + 1]:
                bad = True
            elif j > 0 and x[j - 1] == x[j]:
                bad = True
            elif j < nm1 and x[j] == x[j + 1]:
                bad = True
            if bad:
                x[i], x[j] = xi, xj
    elif mode == "non_aba_strict_no_pm1":
        nm2 = n - 2
        for k in range(steps):
            i = ii_list[k]
            j = jj_list[k]
            if i == j:
                continue
            xi, xj = x[i], x[j]
            if xi == xj:
                continue
            x[i], x[j] = xj, xi
            bad = False
            if (
                (i > 0 and -1 <= x[i - 1] - x[i] <= 1)
                or (i < nm1 and -1 <= x[i] - x[i + 1] <= 1)
                or (j > 0 and -1 <= x[j - 1] - x[j] <= 1)
                or (j < nm1 and -1 <= x[j] - x[j + 1] <= 1)
                or (i >= 2 and x[i - 2] == x[i])
                or (i < nm2 and x[i] == x[i + 2])
                or (j >= 2 and x[j - 2] == x[j])
                or (j < nm2 and x[j] == x[j + 2])
            ):
                bad = True
            if bad:
                x[i], x[j] = xi, xj
    elif mode == "non_aba_no_repeat":
        nm2 = n - 2
        for k in range(steps):
            i = ii_list[k]
            j = jj_list[k]
            if i == j:
                continue
            xi, xj = x[i], x[j]
            if xi == xj:
                continue
            x[i], x[j] = xj, xi
            bad = False
            if (
                (i > 0 and x[i - 1] == x[i])
                or (i < nm1 and x[i] == x[i + 1])
                or (j > 0 and x[j - 1] == x[j])
                or (j < nm1 and x[j] == x[j + 1])
                or (i >= 2 and x[i - 2] == x[i])
                or (i < nm2 and x[i] == x[i + 2])
                or (j >= 2 and x[j - 2] == x[j])
                or (j < nm2 and x[j] == x[j + 2])
            ):
                bad = True
            if bad:
                x[i], x[j] = xi, xj
    else:
        raise ValueError(f"Unknown mode: {mode}")
    return x


# =============================================================================
# Core Metrics: ABA, Lag-3 Return, Kontoyiannis LZ, Bigram Entropy, T_asym
# =============================================================================


def aba_counts_per_seq(seqs: list[list[int]]) -> tuple[list[int], list[int]]:
    abas: list[int] = []
    trips: list[int] = []
    for s in seqs:
        t = len(s) - 2
        trips.append(t)
        c = 0
        for i in range(1, len(s) - 1):
            if s[i - 1] == s[i + 1]:
                c += 1
        abas.append(c)
    return abas, trips


def lag3_return_rate(seqs: list[list[int]]) -> float:
    num = 0
    den = 0
    for s in seqs:
        n = len(s)
        if n >= 4:
            den += n - 3
            for i in range(3, n):
                if s[i] == s[i - 3]:
                    num += 1
    return num / den if den > 0 else float("nan")


def encode_for_lz(seqs: list[list[int]]) -> tuple[str, list[bool]]:
    """Map integer sequences to a Unicode string with distinct unique sentinels."""
    # Map distinct symbol ints to consecutive indices 0..V-1
    sym_map: dict[int, str] = {}
    chars: list[str] = []
    is_sent: list[bool] = []
    sentinel_base = 10000
    if sentinel_base + len(seqs) >= 0xD800:
        raise RuntimeError("Too many sequences for BMP sentinel range")

    for s_idx, s in enumerate(seqs):
        if s_idx > 0:
            chars.append(chr(sentinel_base + s_idx))
            is_sent.append(True)
        for v in s:
            ch = sym_map.get(v)
            if ch is None:
                ch = chr(33 + len(sym_map))
                sym_map[v] = ch
            chars.append(ch)
            is_sent.append(False)
    return "".join(chars), is_sent


def kontoyiannis_lz_entropy(seqs: list[list[int]]) -> float:
    """Kontoyiannis Lempel-Ziv entropy estimate matching Section 4.4.2."""
    s, is_sent = encode_for_lz(seqs)
    n = len(s)
    if n <= 1:
        return float("nan")
    find = s.find
    log2 = math.log2
    total = 0.0
    n_terms = 0
    for i in range(1, n):
        if is_sent[i]:
            continue
        L = 1
        # s.find(s[i:i+L], 0, i + L - 1) searches starts in [0, i - 1]
        while i + L <= n and find(s[i : i + L], 0, i + L - 1) != -1:
            L += 1
        total += L / log2(i + 1)
        n_terms += 1
    return n_terms / total if total > 0.0 else float("nan")


def bigram_cond_entropy(seqs: list[list[int]]) -> float:
    """Empirical conditional entropy H(X_t | X_{t-1}) in bits across within-sequence transitions."""
    out_counts: dict[int, int] = defaultdict(int)
    pair_counts: dict[tuple[int, int], int] = defaultdict(int)
    n_tr = 0
    for s in seqs:
        n_tr += len(s) - 1
        for i in range(len(s) - 1):
            u = s[i]
            v = s[i + 1]
            out_counts[u] += 1
            pair_counts[(u, v)] += 1
    if n_tr == 0:
        return float("nan")
    log2 = math.log2
    h_u = sum(c * log2(c) for c in out_counts.values() if c > 0)
    h_uv = sum(c * log2(c) for c in pair_counts.values() if c > 0)
    return (h_u - h_uv) / n_tr


# =============================================================================
# Parallel Block-Shuffle Evaluation (Order, ABA, LZ, Bigram H2, L1O)
# =============================================================================


def _encode_symbols_to_ints(
    collapsed: list[tuple[str, str, list[Any]]],
    alphabet: str,
) -> tuple[list[list[int]], list[str]]:
    """Convert symbols to ints; COUNT keeps true click counts, RHYTHM_DET maps to 0..V-1."""
    days = [d for _k, d, _s in collapsed]
    if alphabet == "COUNT":
        int_seqs = [[int(x) for x in s] for _k, _d, s in collapsed]
        return int_seqs, days
    vocab = sorted({x for _k, _d, s in collapsed for x in s})
    s2i = {sym: idx for idx, sym in enumerate(vocab)}
    int_seqs = [[s2i[x] for x in s] for _k, _d, s in collapsed]
    return int_seqs, days


def _shuffle_worker_chunk(
    args: tuple[
        list[list[int]],
        list[int],
        int,
        str,
        int,
        int,
        list[int],
        bool,
    ]
) -> dict[str, Any]:
    """Top-level picklable worker for a chunk of shuffle replicates."""
    int_seqs, day_ids, n_days, mode, block, base_seed, rep_indices, compute_l1o_lz = args
    m = len(rep_indices)
    pooled_aba = np.empty(m, dtype=np.float64)
    eqseq_aba = np.empty(m, dtype=np.float64)
    lz_h = np.empty(m, dtype=np.float64)
    h2 = np.empty(m, dtype=np.float64)
    lag3 = np.empty(m, dtype=np.float64)
    day_aba = np.zeros((m, n_days), dtype=np.int64)
    l1o_lz = np.empty((m, n_days), dtype=np.float64) if compute_l1o_lz else None

    for idx_in_chunk, rep in enumerate(rep_indices):
        rng = np.random.default_rng([base_seed, rep])
        shuf_seqs = [block_shuffle_one(s, mode, block, rng) for s in int_seqs]

        abas, trips = aba_counts_per_seq(shuf_seqs)
        tot_t = sum(trips)
        pooled_aba[idx_in_chunk] = sum(abas) / tot_t
        eqseq_aba[idx_in_chunk] = float(
            np.mean([a / t for a, t in zip(abas, trips)])
        )
        for s_i, a_val in enumerate(abas):
            day_aba[idx_in_chunk, day_ids[s_i]] += a_val

        lz_h[idx_in_chunk] = kontoyiannis_lz_entropy(shuf_seqs)
        h2[idx_in_chunk] = bigram_cond_entropy(shuf_seqs)
        lag3[idx_in_chunk] = lag3_return_rate(shuf_seqs)

        if compute_l1o_lz and l1o_lz is not None:
            for d_drop in range(n_days):
                sub = [
                    shuf_seqs[s_i]
                    for s_i in range(len(shuf_seqs))
                    if day_ids[s_i] != d_drop
                ]
                l1o_lz[idx_in_chunk, d_drop] = (
                    kontoyiannis_lz_entropy(sub) if sub else float("nan")
                )

    return {
        "rep_indices": rep_indices,
        "pooled_aba": pooled_aba,
        "eqseq_aba": eqseq_aba,
        "lz_h": lz_h,
        "h2": h2,
        "lag3": lag3,
        "day_aba": day_aba,
        "l1o_lz": l1o_lz,
    }


def evaluate_order_stats(
    collapsed: list[tuple[str, str, list[Any]]],
    alphabet: str,
    mode: str,
    block: int,
    n_shuf: int,
    seed: int = DEFAULT_SEED,
    workers: int = 1,
    compute_l1o_lz: bool = False,
) -> dict[str, Any]:
    """Run observed + constrained block-shuffle evaluation with exact L1O diagnostics."""
    n_seqs = len(collapsed)
    unique_days = sorted({d for _k, d, _s in collapsed})
    n_days = len(unique_days)
    n_syms = sum(len(s) for _k, _d, s in collapsed)
    n_triples = sum(len(s) - 2 for _k, _d, s in collapsed)
    supported = (
        n_days >= MIN_SUPPORT_DAYS
        and n_syms >= MIN_SUPPORT_SYMS
        and n_triples >= MIN_SUPPORT_TRIPLES
    )
    if n_seqs == 0:
        return {
            "n_days": 0,
            "n_seqs": 0,
            "n_syms": 0,
            "n_triples": 0,
            "supported": False,
            "empty": True,
        }

    int_seqs, days = _encode_symbols_to_ints(collapsed, alphabet)
    day_to_id = {d: i for i, d in enumerate(unique_days)}
    day_ids = [day_to_id[d] for d in days]

    # Observed statistics
    obs_abas, obs_trips = aba_counts_per_seq(int_seqs)
    obs_pooled_aba = sum(obs_abas) / n_triples
    obs_eqseq_aba = float(np.mean([a / t for a, t in zip(obs_abas, obs_trips)]))
    obs_lz = kontoyiannis_lz_entropy(int_seqs)
    obs_h2 = bigram_cond_entropy(int_seqs)
    obs_lag3 = lag3_return_rate(int_seqs)

    obs_day_aba = np.zeros(n_days, dtype=np.int64)
    obs_day_trips = np.zeros(n_days, dtype=np.int64)
    for s_i in range(n_seqs):
        obs_day_aba[day_ids[s_i]] += obs_abas[s_i]
        obs_day_trips[day_ids[s_i]] += obs_trips[s_i]

    obs_l1o_lz = None
    if compute_l1o_lz and n_days >= 2:
        obs_l1o_lz = np.empty(n_days, dtype=np.float64)
        for d_drop in range(n_days):
            sub = [int_seqs[s_i] for s_i in range(n_seqs) if day_ids[s_i] != d_drop]
            obs_l1o_lz[d_drop] = kontoyiannis_lz_entropy(sub)

    # Parallelize replicate chunks
    n_workers = max(1, min(workers, n_shuf))
    chunks = [list(range(i, n_shuf, n_workers)) for i in range(n_workers)]
    do_l1o_lz = compute_l1o_lz and n_days >= 2
    task_args = [
        (int_seqs, day_ids, n_days, mode, block, seed, ch, do_l1o_lz)
        for ch in chunks
        if ch
    ]

    if n_workers == 1:
        chunk_results = [_shuffle_worker_chunk(task_args[0])]
    else:
        with ProcessPoolExecutor(max_workers=n_workers) as pool:
            chunk_results = list(pool.map(_shuffle_worker_chunk, task_args))

    null_pooled_aba = np.empty(n_shuf, dtype=np.float64)
    null_eqseq_aba = np.empty(n_shuf, dtype=np.float64)
    null_lz = np.empty(n_shuf, dtype=np.float64)
    null_h2 = np.empty(n_shuf, dtype=np.float64)
    null_lag3 = np.empty(n_shuf, dtype=np.float64)
    null_day_aba = np.zeros((n_shuf, n_days), dtype=np.int64)
    null_l1o_lz = np.empty((n_shuf, n_days), dtype=np.float64) if do_l1o_lz else None

    for res in chunk_results:
        for local_i, rep in enumerate(res["rep_indices"]):
            null_pooled_aba[rep] = res["pooled_aba"][local_i]
            null_eqseq_aba[rep] = res["eqseq_aba"][local_i]
            null_lz[rep] = res["lz_h"][local_i]
            null_h2[rep] = res["h2"][local_i]
            null_lag3[rep] = res["lag3"][local_i]
            null_day_aba[rep, :] = res["day_aba"][local_i, :]
            if do_l1o_lz and null_l1o_lz is not None:
                null_l1o_lz[rep, :] = res["l1o_lz"][local_i, :]

    def summarize_higher(obs: float, null_arr: np.ndarray) -> dict[str, float]:
        mu = float(np.mean(null_arr))
        sd = float(np.std(null_arr, ddof=1))
        exc = obs - mu
        z = exc / sd if sd > 0 else (float("inf") if exc > 0 else 0.0)
        p = float((1 + np.sum(null_arr >= obs - 1e-12)) / (len(null_arr) + 1))
        return {"obs": obs, "null_mean": mu, "null_sd": sd, "excess": exc, "z": z, "p": p}

    def summarize_lower(obs: float, null_arr: np.ndarray) -> dict[str, float]:
        mu = float(np.mean(null_arr))
        sd = float(np.std(null_arr, ddof=1))
        gain = mu - obs
        z = gain / sd if sd > 0 else (float("inf") if gain > 0 else 0.0)
        p = float((1 + np.sum(null_arr <= obs + 1e-12)) / (len(null_arr) + 1))
        return {"obs": obs, "null_mean": mu, "null_sd": sd, "gain": gain, "z": z, "p": p}

    # Exact L1O for ABA_excess (additive across days)
    l1o_aba_list: list[tuple[str, float, float]] = []
    if n_days >= 2:
        tot_obs_aba = int(np.sum(obs_day_aba))
        tot_null_aba = np.sum(null_day_aba, axis=1)
        for d_idx, d_name in enumerate(unique_days):
            rem_trips = n_triples - int(obs_day_trips[d_idx])
            if rem_trips <= 0:
                continue
            rem_obs = (tot_obs_aba - int(obs_day_aba[d_idx])) / rem_trips
            rem_null = (tot_null_aba - null_day_aba[:, d_idx]) / rem_trips
            rem_exc = float(rem_obs - np.mean(rem_null))
            rem_p = float((1 + np.sum(rem_null >= rem_obs - 1e-12)) / (n_shuf + 1))
            l1o_aba_list.append((d_name, rem_exc, rem_p))

    l1o_lz_list: list[tuple[str, float, float]] = []
    if do_l1o_lz and obs_l1o_lz is not None and null_l1o_lz is not None:
        for d_idx, d_name in enumerate(unique_days):
            o_h = float(obs_l1o_lz[d_idx])
            n_h = null_l1o_lz[:, d_idx]
            g = float(np.mean(n_h) - o_h)
            p = float((1 + np.sum(n_h <= o_h + 1e-12)) / (n_shuf + 1))
            l1o_lz_list.append((d_name, g, p))

    return {
        "empty": False,
        "n_days": n_days,
        "n_seqs": n_seqs,
        "n_syms": n_syms,
        "n_triples": n_triples,
        "supported": supported,
        "days": unique_days,
        "aba_pooled": summarize_higher(obs_pooled_aba, null_pooled_aba),
        "aba_eqseq": summarize_higher(obs_eqseq_aba, null_eqseq_aba),
        "lz": summarize_lower(obs_lz, null_lz),
        "h2": summarize_lower(obs_h2, null_h2),
        "lag3": summarize_higher(obs_lag3, null_lag3),
        "null_pooled_aba": null_pooled_aba,
        "null_lz": null_lz,
        "null_h2": null_h2,
        "l1o_aba": l1o_aba_list,
        "l1o_lz": l1o_lz_list,
    }


# =============================================================================
# Whole-Day Time Reversibility T_asym (Section 4.4.3)
# =============================================================================


def compute_t_asym_core(
    day_pair_diffs: dict[str, dict[tuple[Any, Any], int]],
    day_pair_totals: dict[str, dict[tuple[Any, Any], int]],
    days: list[str],
    n_rev: int,
    seed: int = DEFAULT_SEED,
) -> dict[str, Any]:
    """Compute T_obs, vectorized whole-day sign-flip null, p_dir, and top pairs."""
    if not days:
        return {"empty": True, "n_days": 0, "n_transitions": 0, "p_dir": float("nan")}

    all_pairs_set: set[tuple[Any, Any]] = set()
    for d in days:
        all_pairs_set.update(day_pair_totals.get(d, {}).keys())
    pairs = sorted(all_pairs_set)
    if not pairs:
        return {
            "empty": True,
            "n_days": len(days),
            "n_transitions": 0,
            "p_dir": float("nan"),
        }

    p_idx = {p: i for i, p in enumerate(pairs)}
    n_d = len(days)
    n_p = len(pairs)
    M = np.zeros((n_d, n_p), dtype=np.float64)
    w = np.zeros(n_p, dtype=np.float64)

    for di, d in enumerate(days):
        for p, val in day_pair_diffs.get(d, {}).items():
            M[di, p_idx[p]] = val
        for p, val in day_pair_totals.get(d, {}).items():
            w[p_idx[p]] += val

    active = w > 0
    M = M[:, active]
    w = w[active]
    active_pairs = [pairs[i] for i in range(n_p) if active[i]]
    n_transitions = int(np.sum(w))

    m_tot = np.sum(M, axis=0)
    contribs = (m_tot ** 2) / w
    t_obs = float(np.sum(contribs))

    rng = np.random.default_rng(seed)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n_rev, n_d))
    null_m = signs @ M
    t_null = np.sum((null_m ** 2) / w[None, :], axis=1)
    p_dir = float((1 + np.sum(t_null >= t_obs - 1e-12)) / (n_rev + 1))

    # Top asymmetric pairs
    top_pairs: list[tuple[Any, Any, int, int, float]] = []
    for i, (a, b) in enumerate(active_pairs):
        w_i = int(round(w[i]))
        m_i = int(round(m_tot[i]))
        n_fwd = (w_i + m_i) // 2
        n_bwd = (w_i - m_i) // 2
        top_pairs.append((a, b, n_fwd, n_bwd, float(contribs[i])))
    top_pairs.sort(key=lambda x: (-x[4], str(x[0]), str(x[1])))

    return {
        "empty": False,
        "n_days": n_d,
        "n_transitions": n_transitions,
        "n_pairs": len(active_pairs),
        "t_obs": t_obs,
        "t_null_mean": float(np.mean(t_null)),
        "t_null_sd": float(np.std(t_null, ddof=1)),
        "p_dir": p_dir,
        "top_pairs": top_pairs[:5],
    }


def evaluate_time_reversibility(
    collapsed: list[tuple[str, str, list[Any]]],
    n_rev: int = DEFAULT_N_REV,
    seed: int = DEFAULT_SEED,
    group_by_key_instead_of_day: bool = False,
) -> dict[str, Any]:
    """Whole-day reversal test T_asym + exact L1O sensitivity."""
    if not collapsed:
        return {"empty": True, "n_days": 0, "n_seqs": 0, "p_dir": float("nan")}

    day_diffs: dict[str, dict[tuple[Any, Any], int]] = defaultdict(lambda: defaultdict(int))
    day_totals: dict[str, dict[tuple[Any, Any], int]] = defaultdict(lambda: defaultdict(int))
    groups_set: set[str] = set()

    for seq_key, day, syms in collapsed:
        grp = seq_key if group_by_key_instead_of_day else day
        groups_set.add(grp)
        for i in range(len(syms) - 1):
            u, v = syms[i], syms[i + 1]
            if u == v:
                continue
            if u < v:
                pair = (u, v)
                day_diffs[grp][pair] += 1
            else:
                pair = (v, u)
                day_diffs[grp][pair] -= 1
            day_totals[grp][pair] += 1

    days = sorted(groups_set)
    core = compute_t_asym_core(day_diffs, day_totals, days, n_rev=n_rev, seed=seed)
    core["n_seqs"] = len(collapsed)
    core["n_syms"] = sum(len(s) for _k, _d, s in collapsed)
    core["supported"] = (
        len(days) >= MIN_SUPPORT_DAYS
        and core["n_syms"] >= MIN_SUPPORT_SYMS
        and sum(len(s) - 2 for _k, _d, s in collapsed) >= MIN_SUPPORT_TRIPLES
    )

    l1o: list[tuple[str, float, float]] = []
    if len(days) >= 2 and not core.get("empty"):
        for d_drop in days:
            rem = [d for d in days if d != d_drop]
            sub_res = compute_t_asym_core(
                day_diffs, day_totals, rem, n_rev=n_rev, seed=seed
            )
            if not sub_res.get("empty"):
                l1o.append((d_drop, sub_res["p_dir"], sub_res["t_obs"]))
    core["l1o"] = l1o
    return core


# =============================================================================
# Pre-scoring Synthetic Self-Tests (Section 6)
# =============================================================================


def kontoyiannis_lz_bruteforce_ref(seqs: list[list[int]]) -> float:
    """Slow O(N^3) reference implementation on integer tokens for unit testing."""
    tokens: list[tuple[str, int]] = []
    for s_idx, s in enumerate(seqs):
        if s_idx > 0:
            tokens.append(("S", s_idx))
        for v in s:
            tokens.append(("V", v))
    n = len(tokens)
    total = 0.0
    n_terms = 0
    for i in range(1, n):
        if tokens[i][0] == "S":
            continue
        L = 1
        while i + L <= n:
            sub = tokens[i : i + L]
            found = False
            for j in range(0, i):
                if j + L <= n and tokens[j : j + L] == sub:
                    found = True
                    break
            if not found:
                break
            L += 1
        total += L / math.log2(i + 1)
        n_terms += 1
    return n_terms / total


def run_synthetic_self_tests(workers: int) -> None:
    print("=" * 78)
    print("SECTION 1: PRE-SCORING SYNTHETIC SELF-TESTS (PLAN SECTION 6)")
    print("=" * 78)

    # Test 0: Kontoyiannis LZ exact equivalence with brute-force O(N^3) reference
    rng = np.random.default_rng(1001)
    test_seqs = [rng.integers(3, 9, size=int(sz)).tolist() for sz in (12, 18, 15, 21)]
    h_fast = kontoyiannis_lz_entropy(test_seqs)
    h_ref = kontoyiannis_lz_bruteforce_ref(test_seqs)
    assert abs(h_fast - h_ref) < 1e-12, f"LZ mismatch: {h_fast} vs {h_ref}"
    print(f"[PASS] Test 0 (Kontoyiannis LZ vs O(N^3) reference): {h_fast:.10f} == {h_ref:.10f}")

    # Test 1: MCMC block-shuffle invariant test (500 draws, strict_no_pm1 & no_repeat, BLOCK=10 & 4)
    for mode, block in [
        ("strict_no_pm1", 10),
        ("strict_no_pm1", 4),
        ("no_repeat", 10),
        ("no_repeat", 4),
        ("non_aba_strict_no_pm1", 10),
        ("non_aba_no_repeat", 10),
    ]:
        raw = rng.integers(3, 12, size=120).tolist()
        col = collapse_sequence(raw, mode)
        assert len(col) >= 25
        srng = np.random.default_rng(2002)
        n_moved = 0
        for _ in range(500):
            shuf = block_shuffle_one(col, mode, block, srng)
            assert len(shuf) == len(col)
            if shuf != col:
                n_moved += 1
            for b in range(0, len(col), block):
                assert Counter(shuf[b : b + block]) == Counter(col[b : b + block])
            for i in range(len(shuf) - 1):
                if "strict_no_pm1" in mode:
                    assert abs(shuf[i] - shuf[i + 1]) > 1
                else:
                    assert shuf[i] != shuf[i + 1]
            if mode.startswith("non_aba"):
                for i in range(2, len(shuf)):
                    assert shuf[i] != shuf[i - 2]
        assert n_moved > 450, f"MCMC failed to mix for {mode} B={block}: moved={n_moved}"
    print("[PASS] Test 1 (MCMC invariants across 500 draws x 6 mode/block configs): exact block multisets & 0 forbidden pairs")

    # Helper to make synthetic collapsed sequences
    def build_world_a() -> list[tuple[str, str, list[int]]]:
        """World A: Symmetric A-B-A return across 15 days (click counts {3,5,7,9,11})."""
        r = np.random.default_rng(3001)
        alph = [3, 5, 7, 9, 11]
        out = []
        for d in range(1, 16):
            seq = [int(r.choice(alph))]
            seq.append(int(r.choice([a for a in alph if a != seq[-1]])))
            for _ in range(58):
                if r.random() < 0.45:
                    nxt = seq[-2]
                else:
                    nxt = int(r.choice([a for a in alph if a != seq[-1]]))
                seq.append(nxt)
            out.append((f"wa_d{d:02d}", f"2025-01-{d:02d}", seq))
        return out

    def build_world_b() -> list[tuple[str, str, list[int]]]:
        """World B: Directed cycle 3->5->7->9->11->3 with 15% rule probability across 15 days."""
        r = np.random.default_rng(3002)
        alph = [3, 5, 7, 9, 11]
        nxt_map = {3: 5, 5: 7, 7: 9, 9: 11, 11: 3}
        out = []
        for d in range(1, 16):
            seq = [int(r.choice(alph))]
            for _ in range(79):
                if r.random() < 0.15:
                    nxt = nxt_map[seq[-1]]
                else:
                    nxt = int(r.choice([a for a in alph if a != seq[-1]]))
                seq.append(nxt)
            out.append((f"wb_d{d:02d}", f"2025-02-{d:02d}", seq))
        return out

    def build_world_c() -> list[tuple[str, str, list[int]]]:
        """World C: Pure i.i.d. Markov-0 null without forbidden adjacencies across 15 days."""
        r = np.random.default_rng(3003)
        alph = [3, 5, 7, 9, 11]
        out = []
        for d in range(1, 16):
            seq = [int(r.choice(alph))]
            for _ in range(59):
                nxt = int(r.choice([a for a in alph if a != seq[-1]]))
                seq.append(nxt)
            out.append((f"wc_d{d:02d}", f"2025-03-{d:02d}", seq))
        return out

    wa = build_world_a()
    wa_ord = evaluate_order_stats(wa, "COUNT", "strict_no_pm1", 10, 400, seed=DEFAULT_SEED, workers=workers)
    wa_rev = evaluate_time_reversibility(wa, n_rev=5000, seed=DEFAULT_SEED)
    assert wa_ord["aba_pooled"]["excess"] > 0 and wa_ord["aba_pooled"]["p"] <= 0.01
    assert wa_ord["lz"]["gain"] > 0 and wa_ord["lz"]["p"] <= 0.01
    assert wa_rev["p_dir"] > 0.05
    print(
        f"[PASS] Test 2 (World A symmetric ABA): ABA_exc={wa_ord['aba_pooled']['excess']:+.4f} "
        f"(p={wa_ord['aba_pooled']['p']:.4f}), LZ_gain={wa_ord['lz']['gain']:+.4f} "
        f"(p={wa_ord['lz']['p']:.4f}), H2_gain={wa_ord['h2']['gain']:+.4f} (p={wa_ord['h2']['p']:.4f}), "
        f"T_asym p_dir={wa_rev['p_dir']:.4f}"
    )

    wb = build_world_b()
    wb_ord = evaluate_order_stats(wb, "COUNT", "strict_no_pm1", 10, 400, seed=DEFAULT_SEED, workers=workers)
    wb_rev = evaluate_time_reversibility(wb, n_rev=5000, seed=DEFAULT_SEED)
    assert wb_ord["lz"]["gain"] > 0 and wb_ord["lz"]["p"] <= 0.01
    assert wb_rev["p_dir"] <= 0.01
    print(
        f"[PASS] Test 3 (World B directed 15% cycle): LZ_gain={wb_ord['lz']['gain']:+.4f} "
        f"(p={wb_ord['lz']['p']:.4f}), H2_gain={wb_ord['h2']['gain']:+.4f} (p={wb_ord['h2']['p']:.4f}), "
        f"T_asym={wb_rev['t_obs']:.2f} (p_dir={wb_rev['p_dir']:.4f})"
    )

    wc = build_world_c()
    wc_ord = evaluate_order_stats(wc, "COUNT", "strict_no_pm1", 10, 400, seed=DEFAULT_SEED, workers=workers)
    wc_rev = evaluate_time_reversibility(wc, n_rev=5000, seed=DEFAULT_SEED)
    assert wc_ord["aba_pooled"]["p"] > 0.05
    assert wc_ord["lz"]["p"] > 0.05
    assert wc_ord["h2"]["p"] > 0.05
    assert wc_rev["p_dir"] > 0.05
    print(
        f"[PASS] Test 4 (World C Markov-0 null): ABA_exc={wc_ord['aba_pooled']['excess']:+.4f} "
        f"(p={wc_ord['aba_pooled']['p']:.4f}), LZ_gain={wc_ord['lz']['gain']:+.4f} "
        f"(p={wc_ord['lz']['p']:.4f}), H2_gain={wc_ord['h2']['gain']:+.4f} (p={wc_ord['h2']['p']:.4f}), "
        f"T_asym p_dir={wc_rev['p_dir']:.4f}"
    )

    # Test 5: World D chronological-sort detector
    rd = np.random.default_rng(3004)
    sorted_seqs = []
    random_seqs = []
    for d in range(1, 21):
        vals = rd.integers(3, 9, size=45).tolist()
        sorted_seqs.append(SequenceEntry(f"s_{d:02d}", f"2025-04-{d:02d}", sorted(vals), [(v, "E") for v in sorted(vals)]))
        random_seqs.append(SequenceEntry(f"r_{d:02d}", f"2025-05-{d:02d}", vals, [(v, "E") for v in vals]))
    aud_sorted = chronological_sort_audit(sorted_seqs)
    aud_random = chronological_sort_audit(random_seqs)
    assert aud_sorted.excluded_count == 20 and aud_random.excluded_count == 0
    print(
        f"[PASS] Test 5 (World D sort audit): sorted caught={aud_sorted.excluded_count}/20 (100%), "
        f"random flagged={aud_random.excluded_count}/20 (0%)"
    )

    # Planted asymmetry detectable-bound power sweep (for Section 5 Test 2 interpretation)
    print("\nPlanted directed-asymmetry power calibration (5-letter cycle, 100 trials/level, alpha=0.025):")
    for label, n_days_sim, len_per_day in [
        ("S19A-like (14d x 50 sym)", 14, 50),
        ("Large-catalogue-like (60d x 40 sym)", 60, 40),
    ]:
        power_parts = []
        prng = np.random.default_rng(4000 + n_days_sim)
        alph = [3, 5, 7, 9, 11]
        nxt_map = {3: 5, 5: 7, 7: 9, 9: 11, 11: 3}
        for q in (0.05, 0.10, 0.15, 0.20, 0.25):
            hits = 0
            n_trials = 100
            for tr in range(n_trials):
                day_diffs: dict[str, dict[tuple[int, int], int]] = {}
                day_tots: dict[str, dict[tuple[int, int], int]] = {}
                dnames = []
                for di in range(n_days_sim):
                    dn = f"d{di:02d}"
                    dnames.append(dn)
                    dd: dict[tuple[int, int], int] = defaultdict(int)
                    dt: dict[tuple[int, int], int] = defaultdict(int)
                    cur = int(prng.choice(alph))
                    for _ in range(len_per_day - 1):
                        if prng.random() < q:
                            nxt = nxt_map[cur]
                        else:
                            nxt = int(prng.choice([a for a in alph if a != cur]))
                        if cur < nxt:
                            dd[(cur, nxt)] += 1
                            dt[(cur, nxt)] += 1
                        else:
                            dd[(nxt, cur)] -= 1
                            dt[(nxt, cur)] += 1
                        cur = nxt
                    day_diffs[dn] = dd
                    day_tots[dn] = dt
                res = compute_t_asym_core(day_diffs, day_tots, dnames, n_rev=1000, seed=5000 + tr)
                if res["p_dir"] < 0.025:
                    hits += 1
            power_parts.append(f"q={q:.2f}:{hits}%")
        print(f"  {label}: " + ", ".join(power_parts))


# =============================================================================
# Sequence Builders for All Five Archives
# =============================================================================


def build_sequences_by_key(
    records: list[CodaRecord],
    key_fn,
    day_fn,
    sort_fn,
) -> list[SequenceEntry]:
    grouped: dict[str, list[CodaRecord]] = defaultdict(list)
    key_to_day: dict[str, str] = {}
    for rec in records:
        k = key_fn(rec)
        grouped[k].append(rec)
        key_to_day[k] = day_fn(rec)

    seqs: list[SequenceEntry] = []
    for k in sorted(grouped):
        recs = sorted(grouped[k], key=sort_fn)
        seqs.append(
            SequenceEntry(
                seq_key=k,
                day=key_to_day[k],
                counts=[r.nclicks for r in recs],
                rhythms=[r.rhythm for r in recs],
            )
        )
    return seqs


# =============================================================================
# Printing Helpers
# =============================================================================


def fmt_order_line(label: str, res: dict[str, Any]) -> str:
    if res.get("empty"):
        return f"  {label}: EMPTY (0 qualifying sequences)"
    ap = res["aba_pooled"]
    ae = res["aba_eqseq"]
    lz = res["lz"]
    h2 = res["h2"]
    sup = "SUPPORTED" if res["supported"] else "INSUFFICIENT_SUPPORT"
    l1o_aba_str = ""
    if res["l1o_aba"]:
        min_a = min(res["l1o_aba"], key=lambda x: x[1])
        max_a = max(res["l1o_aba"], key=lambda x: x[1])
        l1o_aba_str = f" | L1O_ABA_exc=[{min_a[1]:+.4f} (-{min_a[0]}), {max_a[1]:+.4f} (-{max_a[0]})]"
    l1o_lz_str = ""
    if res["l1o_lz"]:
        min_l = min(res["l1o_lz"], key=lambda x: x[1])
        max_l = max(res["l1o_lz"], key=lambda x: x[1])
        l1o_lz_str = f" | L1O_LZ_gain=[{min_l[1]:+.4f} (-{min_l[0]}), {max_l[1]:+.4f} (-{max_l[0]})]"
    return (
        f"  {label} [{sup}]: days={res['n_days']} seqs={res['n_seqs']} syms={res['n_syms']} triples={res['n_triples']}\n"
        f"    ABA_pooled: obs={ap['obs']:.4f} null={ap['null_mean']:.4f} exc={ap['excess']:+.4f} z={ap['z']:+.2f} p={ap['p']:.4f}\n"
        f"    ABA_eqseq : obs={ae['obs']:.4f} null={ae['null_mean']:.4f} exc={ae['excess']:+.4f} z={ae['z']:+.2f} p={ae['p']:.4f}\n"
        f"    LZ_entropy: obs={lz['obs']:.4f} null={lz['null_mean']:.4f} gain={lz['gain']:+.4f} z={lz['z']:+.2f} p={lz['p']:.4f}\n"
        f"    Bigram_H2 : obs={h2['obs']:.4f} null={h2['null_mean']:.4f} gain={h2['gain']:+.4f} z={h2['z']:+.2f} p={h2['p']:.4f}"
        f"{l1o_aba_str}{l1o_lz_str}"
    )


def fmt_rev_line(label: str, res: dict[str, Any]) -> str:
    if res.get("empty"):
        return f"  {label}: EMPTY"
    sup = "SUPPORTED" if res.get("supported") else "INSUFFICIENT_SUPPORT"
    l1o_str = "L1O=N/A"
    if res.get("l1o"):
        min_p = min(res["l1o"], key=lambda x: x[1])
        max_p = max(res["l1o"], key=lambda x: x[1])
        l1o_str = f"L1O_p_dir=[{min_p[1]:.4f} (-{min_p[0]}), {max_p[1]:.4f} (-{max_p[0]})]"
    tops = ", ".join(
        f"{a}<->{b}({nf}:{nb}, c={c:.2f})" for a, b, nf, nb, c in res.get("top_pairs", [])
    )
    return (
        f"  {label} [{sup}]: days={res['n_days']} seqs={res['n_seqs']} tr={res['n_transitions']} "
        f"T_obs={res['t_obs']:.3f} null={res['t_null_mean']:.3f} p_dir={res['p_dir']:.4f} | {l1o_str}\n"
        f"    Top asymmetric pairs: {tops}"
    )


def print_audit(name: str, aud: SortAuditResult) -> None:
    print(
        f"  {name}: cand(>=20)={aud.total_candidates}, zero_var(RHYTHM_only)={aud.zero_var_count}, "
        f"retained={aud.retained_count}, excluded(<0.50)={aud.excluded_count}, "
        f"median_ratio={aud.median_ratio:.3f}"
    )
    if aud.excluded_details:
        for k, n, od, sd, rat, erat in aud.excluded_details:
            print(
                f"    EXCLUDED {k}: n={n} obs_down={od:.4f} shuf_down={sd:.4f} "
                f"ratio={rat:.4f} (exact_ratio={erat:.4f})"
            )
    if aud.borderline_details:
        for k, n, od, sd, rat, erat in aud.borderline_details:
            tag = "EXCL" if rat < SORT_AUDIT_THRESH else "KEEP"
            print(
                f"    BORDERLINE[{tag}] {k}: n={n} obs_down={od:.4f} shuf_down={sd:.4f} "
                f"ratio={rat:.4f} (exact_ratio={erat:.4f})"
            )


# =============================================================================
# Equal-Collection Pooling & Decision Rules (Section 5)
# =============================================================================


def equal_collection_pool(results_by_name: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Equal-collection average across supported collections."""
    sup = {k: v for k, v in results_by_name.items() if not v.get("empty") and v.get("supported")}
    if not sup:
        return {"empty": True, "collections": []}
    names = sorted(sup.keys())
    k_cnt = len(names)
    obs_aba = float(np.mean([sup[n]["aba_pooled"]["obs"] for n in names]))
    null_aba = np.mean([sup[n]["null_pooled_aba"] for n in names], axis=0)
    aba_exc = obs_aba - float(np.mean(null_aba))
    aba_sd = float(np.std(null_aba, ddof=1))
    aba_z = aba_exc / aba_sd if aba_sd > 0 else float("nan")
    p_aba = float((1 + np.sum(null_aba >= obs_aba - 1e-12)) / (len(null_aba) + 1))

    obs_lz = float(np.mean([sup[n]["lz"]["obs"] for n in names]))
    null_lz = np.mean([sup[n]["null_lz"] for n in names], axis=0)
    lz_gain = float(np.mean(null_lz)) - obs_lz
    lz_sd = float(np.std(null_lz, ddof=1))
    lz_z = lz_gain / lz_sd if lz_sd > 0 else float("nan")
    p_lz = float((1 + np.sum(null_lz <= obs_lz + 1e-12)) / (len(null_lz) + 1))

    obs_h2 = float(np.mean([sup[n]["h2"]["obs"] for n in names]))
    null_h2 = np.mean([sup[n]["null_h2"] for n in names], axis=0)
    h2_gain = float(np.mean(null_h2)) - obs_h2
    h2_sd = float(np.std(null_h2, ddof=1))
    h2_z = h2_gain / h2_sd if h2_sd > 0 else float("nan")
    p_h2 = float((1 + np.sum(null_h2 <= obs_h2 + 1e-12)) / (len(null_h2) + 1))

    # Equal-collection L1O check: dropping any single day in any single collection
    l1o_aba_min = None
    for n in names:
        for d_name, rem_exc, _rp in sup[n]["l1o_aba"]:
            eq_exc = (
                rem_exc + sum(sup[m]["aba_pooled"]["excess"] for m in names if m != n)
            ) / k_cnt
            if l1o_aba_min is None or eq_exc < l1o_aba_min[1]:
                l1o_aba_min = (f"{n}:{d_name}", eq_exc)

    l1o_lz_min = None
    for n in names:
        for d_name, rem_gain, _rp in sup[n]["l1o_lz"]:
            eq_gain = (
                rem_gain + sum(sup[m]["lz"]["gain"] for m in names if m != n)
            ) / k_cnt
            if l1o_lz_min is None or eq_gain < l1o_lz_min[1]:
                l1o_lz_min = (f"{n}:{d_name}", eq_gain)

    return {
        "empty": False,
        "collections": names,
        "aba_obs": obs_aba,
        "aba_null": float(np.mean(null_aba)),
        "aba_excess": aba_exc,
        "aba_z": aba_z,
        "p_aba": p_aba,
        "lz_obs": obs_lz,
        "lz_null": float(np.mean(null_lz)),
        "lz_gain": lz_gain,
        "lz_z": lz_z,
        "p_lz": p_lz,
        "h2_obs": obs_h2,
        "h2_null": float(np.mean(null_h2)),
        "h2_gain": h2_gain,
        "h2_z": h2_z,
        "p_h2": p_h2,
        "l1o_aba_min": l1o_aba_min,
        "l1o_lz_min": l1o_lz_min,
    }


def decide_primary_test_1(
    results_by_name: dict[str, dict[str, Any]],
    pooled: dict[str, Any],
) -> tuple[str, str]:
    """Apply frozen Section 5 decision rule for Primary Test 1."""
    sup_names = pooled.get("collections", [])
    if not sup_names:
        return "Insufficient support", "No independent non-Pacific collection met minimum support."

    indiv_pass = []
    indiv_all_gt005 = True
    for n in sup_names:
        r = results_by_name[n]
        aba_ok = r["aba_pooled"]["excess"] > 0 and r["aba_pooled"]["p"] <= 0.025
        lz_ok = r["lz"]["gain"] > 0 and r["lz"]["p"] <= 0.025
        if aba_ok and lz_ok:
            indiv_pass.append(n)
        if r["aba_pooled"]["p"] <= 0.05 or r["lz"]["p"] <= 0.05:
            indiv_all_gt005 = False

    req_indiv = min(2, len(sup_names))
    l1o_aba_ok = pooled["l1o_aba_min"] is not None and pooled["l1o_aba_min"][1] > 0
    l1o_lz_ok = pooled["l1o_lz_min"] is not None and pooled["l1o_lz_min"][1] > 0
    indiv_l1o_ok = all(
        (min(x[1] for x in results_by_name[n]["l1o_aba"]) > 0 if results_by_name[n]["l1o_aba"] else True)
        and (min(x[1] for x in results_by_name[n]["l1o_lz"]) > 0 if results_by_name[n]["l1o_lz"] else True)
        for n in indiv_pass
    )

    if (
        pooled["aba_excess"] > 0
        and pooled["p_aba"] <= 0.01
        and pooled["lz_gain"] > 0
        and pooled["p_lz"] <= 0.01
        and len(indiv_pass) >= req_indiv
        and l1o_aba_ok
        and l1o_lz_ok
        and indiv_l1o_ok
    ):
        return (
            "Reversible order holds",
            f"Pooled ABA_exc={pooled['aba_excess']:+.4f} (p={pooled['p_aba']:.4f}) & "
            f"LZ_gain={pooled['lz_gain']:+.4f} (p={pooled['p_lz']:.4f}); "
            f"passing collections ({len(indiv_pass)}/{len(sup_names)}): {indiv_pass}; "
            f"L1O min ABA_exc={pooled['l1o_aba_min'][1]:+.4f} & L1O min LZ_gain={pooled['l1o_lz_min'][1]:+.4f}.",
        )
    if (pooled["aba_excess"] <= 0 and pooled["lz_gain"] <= 0) or indiv_all_gt005:
        return (
            "Order fails",
            f"Pooled ABA_exc={pooled['aba_excess']:+.4f} (p={pooled['p_aba']:.4f}), "
            f"LZ_gain={pooled['lz_gain']:+.4f} (p={pooled['p_lz']:.4f}), indiv_all_p>0.05={indiv_all_gt005}.",
        )
    return (
        "Inconclusive",
        f"Mixed criteria: pooled p_aba={pooled['p_aba']:.4f}, p_lz={pooled['p_lz']:.4f}, "
        f"indiv_pass={indiv_pass} (need {req_indiv}), l1o_aba_ok={l1o_aba_ok}, l1o_lz_ok={l1o_lz_ok}.",
    )


def decide_test_2_pair(res_count: dict[str, Any], res_rhythm: dict[str, Any]) -> tuple[str, str]:
    """Apply Section 5 Test 2 rule to a pair of deterministic alphabets (COUNT & RHYTHM_DET)."""
    c_sup = (not res_count.get("empty")) and bool(res_count.get("supported"))
    r_sup = (not res_rhythm.get("empty")) and bool(res_rhythm.get("supported"))
    if not c_sup and not r_sup:
        return "Insufficient support", "Below minimum support on both COUNT and RHYTHM_DET."

    def strong_sig(r: dict[str, Any], sup: bool) -> tuple[bool, bool]:
        if not sup:
            return False, False
        p_ok = r["p_dir"] < 0.025
        l1o_max = max((x[1] for x in r.get("l1o", [])), default=r["p_dir"])
        return p_ok, (p_ok and l1o_max < 0.05)

    c_sig, c_robust = strong_sig(res_count, c_sup)
    r_sig, r_robust = strong_sig(res_rhythm, r_sup)

    if c_sup and r_sup:
        if c_robust and r_robust:
            return (
                "Directed asymmetry detected",
                f"COUNT p_dir={res_count['p_dir']:.4f} & RHYTHM_DET p_dir={res_rhythm['p_dir']:.4f}, both L1O max < 0.05.",
            )
        if (not c_sig) and (not r_sig):
            return (
                "No time direction detected (reversible)",
                f"COUNT p_dir={res_count['p_dir']:.4f} & RHYTHM_DET p_dir={res_rhythm['p_dir']:.4f} (both >= 0.025).",
            )
        return (
            "Inconclusive",
            f"COUNT p_dir={res_count['p_dir']:.4f} (sig={c_sig}, robust={c_robust}), "
            f"RHYTHM_DET p_dir={res_rhythm['p_dir']:.4f} (sig={r_sig}, robust={r_robust}).",
        )

    # Exactly one alphabet supported
    which = "COUNT" if c_sup else "RHYTHM_DET"
    r_only = res_count if c_sup else res_rhythm
    sig_only, rob_only = (c_sig, c_robust) if c_sup else (r_sig, r_robust)
    if not sig_only:
        return (
            "No time direction detected (reversible; single-alphabet support)",
            f"Only {which} met minimum support: p_dir={r_only['p_dir']:.4f} (>= 0.025).",
        )
    return (
        "Inconclusive",
        f"Only {which} met minimum support: p_dir={r_only['p_dir']:.4f} (sig={sig_only}, robust={rob_only}); other alphabet unsupported.",
    )


# =============================================================================
# Main Execution Pipeline
# =============================================================================


def main() -> int:
    t0 = time.monotonic()
    ap = argparse.ArgumentParser(
        description="Blind independent verifier for T-1852 coda order & reversibility."
    )
    ap.add_argument("inputs_dir", type=Path, help="Directory containing verified input archives.")
    ap.add_argument(
        "--manifest",
        type=Path,
        default=Path(__file__).resolve().parent / "coda-order-reversibility.sha256",
        help="Path to SHA-256 manifest.",
    )
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1))
    ap.add_argument("--n-shuf", type=int, default=DEFAULT_N_SHUF)
    ap.add_argument("--n-rev", type=int, default=DEFAULT_N_REV)
    args = ap.parse_args()

    print("=" * 78)
    print("T-1852 BLIND INDEPENDENT VERIFICATION RUN")
    print("=" * 78)
    print(f"Python: {sys.version.split()[0]} | NumPy: {np.__version__} | Workers: {args.workers}")
    print(f"Parameters: N_SHUF={args.n_shuf}, N_REV={args.n_rev}, SEED={DEFAULT_SEED}, SORT_PERMS={SORT_AUDIT_PERMS}")

    # Step 0: Verify SHA-256 of all 31 manifest inputs BEFORE any parsing/scoring
    verified = verify_manifest(args.inputs_dir, args.manifest)
    print(f"[PASS] SHA-256 manifest verified: {len(verified)}/{len(verified)} files matched.")

    # Step 1: Pre-scoring synthetic self-tests (Section 6)
    run_synthetic_self_tests(workers=args.workers)

    # Step 2: Parse all 5 verified archives
    print("\n" + "=" * 78)
    print("SECTION 2: ARCHIVE PARSING & PRE-SCORING CHRONOLOGICAL SORT AUDIT")
    print("=" * 78)

    s782m_recs, s782m_stats = parse_s782m(args.inputs_dir)
    s28v_recs, s28v_stats = parse_s28v(args.inputs_dir)
    s03_recs, s03_stats = parse_s03(args.inputs_dir)
    s19a_recs, s19a_stats = parse_s19a(args.inputs_dir)
    s04_recs, s04_stats = parse_s04(args.inputs_dir)

    print("Parse summaries:")
    print(f"  S782M: {s782m_stats}")
    print(f"  S28V (FULL all years): {s28v_stats}")
    print(f"  S03  : {s03_stats} (date range: {min(r.day for r in s03_recs)} .. {max(r.day for r in s03_recs)})")
    print(f"  S19A : total={s19a_stats['total_rows']}, dropped_sw133b={s19a_stats['dropped_sw133b']}, "
          f"selected_tag_rows={s19a_stats['selected_tag_rows']}, dropped_bad_ici={s19a_stats.get('dropped_bad_ici', 0)}, "
          f"valid_rows={s19a_stats['valid_rows']}, dates={len(s19a_stats['chosen_tags'])}")
    print(f"    Chosen 14 tags: {sorted(s19a_stats['chosen_tags'].items())}")
    print(f"  S04  : total_files={s04_stats['total_files']}, excluded={s04_stats['excluded_files']}, "
          f"retained={s04_stats['retained_files']}, valid_rows={s04_stats['valid_rows']}")

    # Build primary sequence collections
    # S782M: sorted by integer codanum within (loc, date)
    s782m_day_seqs = build_sequences_by_key(
        s782m_recs,
        key_fn=lambda r: f"{r.meta['loc']}|{r.day}",
        day_fn=lambda r: r.day,
        sort_fn=lambda r: (r.meta["codanum"], r.meta["row_idx"]),
    )
    # S782M by individual recording file (S2)
    s782m_file_seqs = build_sequences_by_key(
        s782m_recs,
        key_fn=lambda r: f"{r.meta['loc']}|{r.day}|{r.meta['file']}",
        day_fn=lambda r: r.day,
        sort_fn=lambda r: (r.meta["codanum"], r.meta["row_idx"]),
    )

    # S28V windows: sheet row order within (LocName, Year, Month, Day)
    s28v_1820_recs = [r for r in s28v_recs if r.meta["year"] in (2018, 2019, 2020)]
    s28v_8195_recs = [r for r in s28v_recs if 1981 <= r.meta["year"] <= 1995]
    s28v_1112_recs = [r for r in s28v_recs if r.meta["year"] in (2011, 2012)]
    s28v_0510_recs = [r for r in s28v_recs if 2005 <= r.meta["year"] <= 2010]

    def build_s28v_seqs(recs: list[CodaRecord], merge_loc: bool = False) -> list[SequenceEntry]:
        if merge_loc:
            return build_sequences_by_key(
                recs,
                key_fn=lambda r: r.day,
                day_fn=lambda r: r.day,
                sort_fn=lambda r: r.meta["row_idx"],
            )
        return build_sequences_by_key(
            recs,
            key_fn=lambda r: f"{r.meta['loc'] or 'BLANK'}|{r.day}",
            day_fn=lambda r: r.day,
            sort_fn=lambda r: r.meta["row_idx"],
        )

    s28v_1820_seqs = build_s28v_seqs(s28v_1820_recs)
    s28v_1820_merged_seqs = build_s28v_seqs(s28v_1820_recs, merge_loc=True)
    s28v_8195_seqs = build_s28v_seqs(s28v_8195_recs)
    s28v_1112_seqs = build_s28v_seqs(s28v_1112_recs)
    s28v_0510_seqs = build_s28v_seqs(s28v_0510_recs)

    # S03: sorted by numeric suffix of codanum within date
    s03_seqs = build_sequences_by_key(
        s03_recs,
        key_fn=lambda r: r.day,
        day_fn=lambda r: r.day,
        sort_fn=lambda r: (r.meta["codanum"], r.meta["row_idx"]),
    )

    # S19A: BOTH whole-day (sorted by TsTo, matching T-1805 14-day series) AND per-REC (split at REC)
    s19a_bywhale_day = build_sequences_by_key(
        s19a_recs,
        key_fn=lambda r: f"{r.day}|W{r.meta['whale']}",
        day_fn=lambda r: r.day,
        sort_fn=lambda r: (r.meta["tsto"], r.meta["row_idx"]),
    )
    s19a_focal_day = build_sequences_by_key(
        [r for r in s19a_recs if r.meta["focal"] == 1],
        key_fn=lambda r: f"{r.day}|F1",
        day_fn=lambda r: r.day,
        sort_fn=lambda r: (r.meta["tsto"], r.meta["row_idx"]),
    )
    s19a_all_day = build_sequences_by_key(
        s19a_recs,
        key_fn=lambda r: f"{r.day}|ALL",
        day_fn=lambda r: r.day,
        sort_fn=lambda r: (r.meta["tsto"], r.meta["row_idx"]),
    )
    s19a_bywhale_rec = build_sequences_by_key(
        s19a_recs,
        key_fn=lambda r: f"{r.day}|{r.meta['rec']}|W{r.meta['whale']}",
        day_fn=lambda r: r.day,
        sort_fn=lambda r: (r.meta["tsto"], r.meta["row_idx"]),
    )
    s19a_focal_rec = build_sequences_by_key(
        [r for r in s19a_recs if r.meta["focal"] == 1],
        key_fn=lambda r: f"{r.day}|{r.meta['rec']}|F1",
        day_fn=lambda r: r.day,
        sort_fn=lambda r: (r.meta["tsto"], r.meta["row_idx"]),
    )
    s19a_all_rec = build_sequences_by_key(
        s19a_recs,
        key_fn=lambda r: f"{r.day}|{r.meta['rec']}|ALL",
        day_fn=lambda r: r.day,
        sort_fn=lambda r: (r.meta["tsto"], r.meta["row_idx"]),
    )

    # S04: BOTH per-sheet (click-1 time within sheet) AND pooled within tag-day (clip_num, click-1 time)
    s04_focal_tag = build_sequences_by_key(
        [r for r in s04_recs if r.meta["focal"] == 1],
        key_fn=lambda r: f"{r.day}|{r.meta['tag']}|F1",
        day_fn=lambda r: r.day,
        sort_fn=lambda r: (r.meta["clip_num"], r.meta["t0"], r.meta["row_idx"]),
    )
    s04_byrole_tag = build_sequences_by_key(
        s04_recs,
        key_fn=lambda r: f"{r.day}|{r.meta['tag']}|F{r.meta['focal']}",
        day_fn=lambda r: r.day,
        sort_fn=lambda r: (r.meta["clip_num"], r.meta["t0"], r.meta["row_idx"]),
    )
    s04_all_tag = build_sequences_by_key(
        s04_recs,
        key_fn=lambda r: f"{r.day}|{r.meta['tag']}|ALL",
        day_fn=lambda r: r.day,
        sort_fn=lambda r: (r.meta["clip_num"], r.meta["t0"], r.meta["row_idx"]),
    )
    s04_focal_sheet = build_sequences_by_key(
        [r for r in s04_recs if r.meta["focal"] == 1],
        key_fn=lambda r: f"{r.day}|{r.meta['file']}|F1",
        day_fn=lambda r: r.day,
        sort_fn=lambda r: (r.meta["t0"], r.meta["row_idx"]),
    )
    s04_byrole_sheet = build_sequences_by_key(
        s04_recs,
        key_fn=lambda r: f"{r.day}|{r.meta['file']}|F{r.meta['focal']}",
        day_fn=lambda r: r.day,
        sort_fn=lambda r: (r.meta["t0"], r.meta["row_idx"]),
    )
    s04_all_sheet = build_sequences_by_key(
        s04_recs,
        key_fn=lambda r: f"{r.day}|{r.meta['file']}|ALL",
        day_fn=lambda r: r.day,
        sort_fn=lambda r: (r.meta["t0"], r.meta["row_idx"]),
    )

    # Run Pre-scoring Chronological Sort Audit on EVERY collection
    print("\nPre-scoring Chronological Sort Audit (obs_down / shuf_down < 0.50 excluded):")
    aud_s782m = chronological_sort_audit(s782m_day_seqs)
    aud_s782m_file = chronological_sort_audit(s782m_file_seqs)
    aud_s28v_1820 = chronological_sort_audit(s28v_1820_seqs)
    aud_s28v_1820_merged = chronological_sort_audit(s28v_1820_merged_seqs)
    aud_s28v_8195 = chronological_sort_audit(s28v_8195_seqs)
    aud_s28v_1112 = chronological_sort_audit(s28v_1112_seqs)
    aud_s28v_0510 = chronological_sort_audit(s28v_0510_seqs)
    aud_s03 = chronological_sort_audit(s03_seqs)
    aud_s19a_bw_day = chronological_sort_audit(s19a_bywhale_day)
    aud_s19a_f1_day = chronological_sort_audit(s19a_focal_day)
    aud_s19a_all_day = chronological_sort_audit(s19a_all_day)
    aud_s19a_bw_rec = chronological_sort_audit(s19a_bywhale_rec)
    aud_s19a_f1_rec = chronological_sort_audit(s19a_focal_rec)
    aud_s19a_all_rec = chronological_sort_audit(s19a_all_rec)
    aud_s04_f1_tag = chronological_sort_audit(s04_focal_tag)
    aud_s04_br_tag = chronological_sort_audit(s04_byrole_tag)
    aud_s04_all_tag = chronological_sort_audit(s04_all_tag)
    aud_s04_f1_sheet = chronological_sort_audit(s04_focal_sheet)
    aud_s04_br_sheet = chronological_sort_audit(s04_byrole_sheet)
    aud_s04_all_sheet = chronological_sort_audit(s04_all_sheet)

    for nm, ad in [
        ("S782M (loc,date)", aud_s782m),
        ("S782M (by file)", aud_s782m_file),
        ("S28V 2018-2020 (LocName,Y,M,D)", aud_s28v_1820),
        ("S28V 2018-2020 (Y,M,D merged)", aud_s28v_1820_merged),
        ("S28V 1981-1995 (LocName,Y,M,D)", aud_s28v_8195),
        ("S28V 2011-2012 (LocName,Y,M,D)", aud_s28v_1112),
        ("S28V 2005-2010 [EXCLUDED T-1459 sanity check]", aud_s28v_0510),
        ("S03 (date)", aud_s03),
        ("S19A by-Whale (whole-day)", aud_s19a_bw_day),
        ("S19A Focal==1 (whole-day)", aud_s19a_f1_day),
        ("S19A All-voices (whole-day)", aud_s19a_all_day),
        ("S19A by-Whale (per-REC)", aud_s19a_bw_rec),
        ("S19A Focal==1 (per-REC)", aud_s19a_f1_rec),
        ("S19A All-voices (per-REC)", aud_s19a_all_rec),
        ("S04 Focal==1 (pooled tag-day)", aud_s04_f1_tag),
        ("S04 by-Focal-role (pooled tag-day)", aud_s04_br_tag),
        ("S04 All-voices (pooled tag-day)", aud_s04_all_tag),
        ("S04 Focal==1 (per-sheet)", aud_s04_f1_sheet),
        ("S04 by-Focal-role (per-sheet)", aud_s04_br_sheet),
        ("S04 All-voices (per-sheet)", aud_s04_all_sheet),
    ]:
        print_audit(nm, ad)

    # Note: For explicitly timestamped tags S19A & S04, we follow the hard exclusion rule
    # uniformly across all collections AND check if any timestamped sequence was excluded!

    # =========================================================================
    # SECTION 3: PRIMARY TEST 1 (COUNT, strict_no_pm1, BLOCK = 10)
    # =========================================================================
    print("\n" + "=" * 78)
    print("SECTION 3: PRIMARY TEST 1 — COUNT, strict_no_pm1, BLOCK = 10")
    print("=" * 78)

    primary_audits = {
        "S782M": aud_s782m,
        "S28V_2018_2020": aud_s28v_1820,
        "S03": aud_s03,
    }
    p1_collapsed: dict[str, list[tuple[str, str, list[Any]]]] = {}
    p1_results: dict[str, dict[str, Any]] = {}
    for name, aud in primary_audits.items():
        col = prepare_collapsed_sequences(aud.retained, "COUNT", "strict_no_pm1")
        p1_collapsed[name] = col
        res = evaluate_order_stats(
            col,
            "COUNT",
            "strict_no_pm1",
            block=10,
            n_shuf=args.n_shuf,
            seed=DEFAULT_SEED,
            workers=args.workers,
            compute_l1o_lz=True,
        )
        p1_results[name] = res
        print(fmt_order_line(name, res))

    p1_eq_pool = equal_collection_pool(p1_results)
    if not p1_eq_pool["empty"]:
        print(
            f"\n  EQUAL-COLLECTION POOL {p1_eq_pool['collections']}:\n"
            f"    ABA_pooled: obs={p1_eq_pool['aba_obs']:.4f} null={p1_eq_pool['aba_null']:.4f} "
            f"exc={p1_eq_pool['aba_excess']:+.4f} z={p1_eq_pool['aba_z']:+.2f} p={p1_eq_pool['p_aba']:.4f} "
            f"| L1O_min={p1_eq_pool['l1o_aba_min'][1]:+.4f} (-{p1_eq_pool['l1o_aba_min'][0]})\n"
            f"    LZ_entropy: obs={p1_eq_pool['lz_obs']:.4f} null={p1_eq_pool['lz_null']:.4f} "
            f"gain={p1_eq_pool['lz_gain']:+.4f} z={p1_eq_pool['lz_z']:+.2f} p={p1_eq_pool['p_lz']:.4f} "
            f"| L1O_min={p1_eq_pool['l1o_lz_min'][1]:+.4f} (-{p1_eq_pool['l1o_lz_min'][0]})\n"
            f"    Bigram_H2 : obs={p1_eq_pool['h2_obs']:.4f} null={p1_eq_pool['h2_null']:.4f} "
            f"gain={p1_eq_pool['h2_gain']:+.4f} z={p1_eq_pool['h2_z']:+.2f} p={p1_eq_pool['p_h2']:.4f}"
        )

    # Also check raw concatenation across supported non-Pacific collections
    raw_sup_col = [
        (f"{nm}|{k}", f"{nm}|{d}", s)
        for nm in p1_eq_pool.get("collections", [])
        for k, d, s in p1_collapsed[nm]
    ]
    if raw_sup_col:
        p1_raw_pool = evaluate_order_stats(
            raw_sup_col,
            "COUNT",
            "strict_no_pm1",
            block=10,
            n_shuf=args.n_shuf,
            seed=DEFAULT_SEED,
            workers=args.workers,
            compute_l1o_lz=False,
        )
        print(fmt_order_line("RAW-POOLED (supported non-Pacific)", p1_raw_pool))

    p1_verdict, p1_reason = decide_primary_test_1(p1_results, p1_eq_pool)
    print(f"\n  >>> PRIMARY TEST 1 VERDICT: {p1_verdict} — {p1_reason}")

    # =========================================================================
    # SECTION 4: PRIMARY TEST 2 — WHOLE-DAY TIME REVERSIBILITY (T_asym)
    # =========================================================================
    print("\n" + "=" * 78)
    print("SECTION 4: PRIMARY TEST 2 — WHOLE-DAY TIME REVERSIBILITY (N_REV = 10,000)")
    print("=" * 78)

    print("\n--- Test 2a: Deterministic S19A Single Callers & S04 Secondary ---")
    t2a_store: dict[str, dict[str, Any]] = {}
    s19a_t2_specs = [
        ("S19A by-Whale (whole-day)", aud_s19a_bw_day),
        ("S19A Focal==1 (whole-day)", aud_s19a_f1_day),
        ("S19A by-Whale (per-REC)", aud_s19a_bw_rec),
        ("S19A Focal==1 (per-REC)", aud_s19a_f1_rec),
        ("S04 Focal==1 (pooled tag-day)", aud_s04_f1_tag),
        ("S04 by-Focal-role (pooled tag-day)", aud_s04_br_tag),
        ("S04 Focal==1 (per-sheet)", aud_s04_f1_sheet),
    ]
    for grp_name, aud in s19a_t2_specs:
        for alph, mode in [
            ("COUNT", "no_repeat"),
            ("COUNT", "strict_no_pm1"),
            ("RHYTHM_DET", "no_repeat"),
        ]:
            col = prepare_collapsed_sequences(
                aud.retained,
                alph,
                mode,
                include_zero_var=aud.zero_var_only_rhythm,
            )
            res = evaluate_time_reversibility(col, n_rev=args.n_rev, seed=DEFAULT_SEED)
            key = f"{grp_name} | {alph} {mode}"
            t2a_store[key] = res
            print(fmt_rev_line(key, res))

    # Apply Test 2a frozen verdicts for S19A by-Whale and Focal==1
    for grp_name in [
        "S19A by-Whale (whole-day)",
        "S19A Focal==1 (whole-day)",
        "S19A by-Whale (per-REC)",
        "S19A Focal==1 (per-REC)",
    ]:
        v_nr, r_nr = decide_test_2_pair(
            t2a_store[f"{grp_name} | COUNT no_repeat"],
            t2a_store[f"{grp_name} | RHYTHM_DET no_repeat"],
        )
        v_sp, r_sp = decide_test_2_pair(
            t2a_store[f"{grp_name} | COUNT strict_no_pm1"],
            t2a_store[f"{grp_name} | RHYTHM_DET no_repeat"],
        )
        print(f"  >>> TEST 2a VERDICT [{grp_name}, COUNT no_repeat vs RHYTHM_DET]: {v_nr} ({r_nr})")
        print(f"  >>> TEST 2a VERDICT [{grp_name}, COUNT strict_no_pm1 vs RHYTHM_DET]: {v_sp} ({r_sp})")

    print("\n--- Test 2b: Independent Non-Pacific Collections (S782M, S28V 2018-2020, S03) ---")
    t2b_store: dict[str, dict[str, Any]] = {}
    for name, aud in primary_audits.items():
        for alph, mode in [
            ("COUNT", "no_repeat"),
            ("COUNT", "strict_no_pm1"),
            ("RHYTHM_DET", "no_repeat"),
        ]:
            col = prepare_collapsed_sequences(
                aud.retained,
                alph,
                mode,
                include_zero_var=aud.zero_var_only_rhythm,
            )
            res = evaluate_time_reversibility(col, n_rev=args.n_rev, seed=DEFAULT_SEED)
            key = f"{name} | {alph} {mode}"
            t2b_store[key] = res
            print(fmt_rev_line(key, res))

    # Check S782M sensitivity: grouping by (loc, day) vs calendar day (2 shared dates: 2006-07-23, 2006-07-24)
    print("  [S782M grouping check: (loc, day) vs calendar day for T_asym]:")
    for alph, mode in [("COUNT", "no_repeat"), ("COUNT", "strict_no_pm1"), ("RHYTHM_DET", "no_repeat")]:
        col = prepare_collapsed_sequences(
            aud_s782m.retained, alph, mode, include_zero_var=aud_s782m.zero_var_only_rhythm
        )
        res_ld = evaluate_time_reversibility(
            col, n_rev=args.n_rev, seed=DEFAULT_SEED, group_by_key_instead_of_day=True
        )
        print(fmt_rev_line(f"S782M (loc,day) | {alph} {mode}", res_ld))

    for name in ("S782M", "S28V_2018_2020", "S03"):
        v_nr, r_nr = decide_test_2_pair(
            t2b_store[f"{name} | COUNT no_repeat"],
            t2b_store[f"{name} | RHYTHM_DET no_repeat"],
        )
        v_sp, r_sp = decide_test_2_pair(
            t2b_store[f"{name} | COUNT strict_no_pm1"],
            t2b_store[f"{name} | RHYTHM_DET no_repeat"],
        )
        print(f"  >>> TEST 2b VERDICT [{name}, no_repeat]: {v_nr} ({r_nr})")
        print(f"  >>> TEST 2b VERDICT [{name}, strict_no_pm1]: {v_sp} ({r_sp})")

    # =========================================================================
    # SECTION 5: RIVAL S4 — SINGLE-CALLER VS POOLED-VOICE CONTRAST (S19A & S04)
    # =========================================================================
    print("\n" + "=" * 78)
    print("SECTION 5: RIVAL S4 — SINGLE-CALLER VS POOLED-VOICE CONTRAST (S19A & S04)")
    print("=" * 78)

    s4_groups = [
        ("S19A Focal==1 (whole-day)", aud_s19a_f1_day),
        ("S19A by-Whale (whole-day)", aud_s19a_bw_day),
        ("S19A All-voices (whole-day)", aud_s19a_all_day),
        ("S19A Focal==1 (per-REC)", aud_s19a_f1_rec),
        ("S19A by-Whale (per-REC)", aud_s19a_bw_rec),
        ("S19A All-voices (per-REC)", aud_s19a_all_rec),
        ("S04 Focal==1 (pooled tag-day)", aud_s04_f1_tag),
        ("S04 by-Focal-role (pooled tag-day)", aud_s04_br_tag),
        ("S04 All-voices (pooled tag-day)", aud_s04_all_tag),
        ("S04 Focal==1 (per-sheet)", aud_s04_f1_sheet),
        ("S04 by-Focal-role (per-sheet)", aud_s04_br_sheet),
        ("S04 All-voices (per-sheet)", aud_s04_all_sheet),
    ]
    for alph, mode, blk in [
        ("COUNT", "strict_no_pm1", 10),
        ("COUNT", "no_repeat", 10),
        ("RHYTHM_DET", "no_repeat", 10),
        ("COUNT", "strict_no_pm1", 4),
    ]:
        print(f"\n--- S4 Contrast: {alph} | {mode} | BLOCK={blk} ---")
        for gname, aud in s4_groups:
            col = prepare_collapsed_sequences(
                aud.retained, alph, mode, include_zero_var=aud.zero_var_only_rhythm
            )
            do_l1o = gname.startswith("S19A") and blk == 10 and ("whole-day" in gname)
            res = evaluate_order_stats(
                col,
                alph,
                mode,
                block=blk,
                n_shuf=args.n_shuf,
                seed=DEFAULT_SEED,
                workers=args.workers,
                compute_l1o_lz=do_l1o,
            )
            print(fmt_order_line(gname, res))

    # =========================================================================
    # SECTION 6: PRE-REGISTERED SENSITIVITIES (S1, S1b, S2, S3, S5, S6)
    # =========================================================================
    print("\n" + "=" * 78)
    print("SECTION 6: PRE-REGISTERED SENSITIVITIES (S1, S1b, S2, S3, S5, S6)")
    print("=" * 78)

    # --- S1: BLOCK = 4 (COUNT, strict_no_pm1) ---
    print("\n--- S1: Tightened Block Size BLOCK = 4 (COUNT, strict_no_pm1) ---")
    s1_res = {}
    for name, aud in primary_audits.items():
        col = prepare_collapsed_sequences(aud.retained, "COUNT", "strict_no_pm1")
        res = evaluate_order_stats(
            col, "COUNT", "strict_no_pm1", block=4, n_shuf=args.n_shuf, seed=DEFAULT_SEED, workers=args.workers
        )
        s1_res[name] = res
        print(fmt_order_line(f"{name} (B=4)", res))
    s1_pool = equal_collection_pool(s1_res)
    if not s1_pool["empty"]:
        print(
            f"  S1 EQUAL-COLLECTION POOL {s1_pool['collections']}: "
            f"ABA_exc={s1_pool['aba_excess']:+.4f} (p={s1_pool['p_aba']:.4f}), "
            f"LZ_gain={s1_pool['lz_gain']:+.4f} (p={s1_pool['p_lz']:.4f}), "
            f"H2_gain={s1_pool['h2_gain']:+.4f} (p={s1_pool['p_h2']:.4f})"
        )

    # --- S1b: COUNT no_repeat (BLOCK = 10) — Rival 1 H_miscount comparison ---
    print("\n--- S1b: COUNT no_repeat, BLOCK = 10 (Rival 1 H_miscount contrast) ---")
    s1b_res = {}
    for name, aud in primary_audits.items():
        col = prepare_collapsed_sequences(aud.retained, "COUNT", "no_repeat")
        res = evaluate_order_stats(
            col, "COUNT", "no_repeat", block=10, n_shuf=args.n_shuf, seed=DEFAULT_SEED, workers=args.workers
        )
        s1b_res[name] = res
        print(fmt_order_line(f"{name} (COUNT no_repeat)", res))
    s1b_pool = equal_collection_pool(s1b_res)
    if not s1b_pool["empty"]:
        print(
            f"  S1b EQUAL-COLLECTION POOL {s1b_pool['collections']}: "
            f"ABA_exc={s1b_pool['aba_excess']:+.4f} (p={s1b_pool['p_aba']:.4f}), "
            f"LZ_gain={s1b_pool['lz_gain']:+.4f} (p={s1b_pool['p_lz']:.4f}), "
            f"H2_gain={s1b_pool['h2_gain']:+.4f} (p={s1b_pool['p_h2']:.4f})"
        )

    # --- S2: S782M by individual file & by dialect (BAL vs HEL, and slow vs fast) ---
    print("\n--- S2: S782M by Individual File & by Dialect (BAL vs HEL; slow vs fast) ---")
    for alph, mode in [("COUNT", "strict_no_pm1"), ("COUNT", "no_repeat"), ("RHYTHM_DET", "no_repeat")]:
        col_f = prepare_collapsed_sequences(
            aud_s782m_file.retained, alph, mode, include_zero_var=aud_s782m_file.zero_var_only_rhythm
        )
        res_f = evaluate_order_stats(
            col_f, alph, mode, block=10, n_shuf=args.n_shuf, seed=DEFAULT_SEED, workers=args.workers
        )
        rev_f = evaluate_time_reversibility(col_f, n_rev=args.n_rev, seed=DEFAULT_SEED)
        print(fmt_order_line(f"S782M by-file | {alph} {mode}", res_f))
        print(fmt_rev_line(f"S782M by-file | {alph} {mode} T_asym", rev_f))

    # Split retained S782M (loc,date) sequences by loc (BAL vs HEL)
    for loc_code, loc_label in [("BAL", "Balearic"), ("HEL", "Hellenic")]:
        sub_ret = [s for s in aud_s782m.retained if s.seq_key.startswith(f"{loc_code}|")]
        sub_zv = [s for s in aud_s782m.zero_var_only_rhythm if s.seq_key.startswith(f"{loc_code}|")]
        for alph, mode in [("COUNT", "strict_no_pm1"), ("COUNT", "no_repeat"), ("RHYTHM_DET", "no_repeat")]:
            col = prepare_collapsed_sequences(sub_ret, alph, mode, include_zero_var=sub_zv)
            res = evaluate_order_stats(
                col, alph, mode, block=10, n_shuf=args.n_shuf, seed=DEFAULT_SEED, workers=args.workers
            )
            rev = evaluate_time_reversibility(col, n_rev=args.n_rev, seed=DEFAULT_SEED)
            print(fmt_order_line(f"S782M {loc_label} ({loc_code}) | {alph} {mode}", res))
            print(fmt_rev_line(f"S782M {loc_label} ({loc_code}) | {alph} {mode} T_asym", rev))

    # Also check dialectname ('slow' vs 'fast') explicitly
    for dname in ("slow", "fast"):
        sub_recs = [r for r in s782m_recs if r.meta["dialectname"] == dname]
        sub_seqs = build_sequences_by_key(
            sub_recs,
            key_fn=lambda r: f"{r.meta['loc']}|{r.day}",
            day_fn=lambda r: r.day,
            sort_fn=lambda r: (r.meta["codanum"], r.meta["row_idx"]),
        )
        sub_aud = chronological_sort_audit(sub_seqs)
        col = prepare_collapsed_sequences(sub_aud.retained, "COUNT", "strict_no_pm1")
        res = evaluate_order_stats(
            col, "COUNT", "strict_no_pm1", block=10, n_shuf=args.n_shuf, seed=DEFAULT_SEED, workers=args.workers
        )
        rev = evaluate_time_reversibility(col, n_rev=args.n_rev, seed=DEFAULT_SEED)
        print(fmt_order_line(f"S782M dialectname={dname} | COUNT strict_no_pm1", res))
        print(fmt_rev_line(f"S782M dialectname={dname} | COUNT strict_no_pm1 T_asym", rev))

    # --- S3: S28V historical (1981-1995, 2011-2012), merged-date check, and 2018-2020 by LocName & FVUnit ---
    print("\n--- S3: S28V Historical Windows (1981-1995, 2011-2012) & 2018-2020 Island/FVUnit Splits ---")
    print("  Note: No 'Clan' column exists in rsos211737_si_002.xlsx (sheet FULL has FVUnit, SGUnit, THUnit, LocName).")
    for label, aud in [
        ("S28V 1981-1995", aud_s28v_8195),
        ("S28V 2011-2012", aud_s28v_1112),
        ("S28V 2018-2020 (merged Y-M-D)", aud_s28v_1820_merged),
    ]:
        for alph, mode in [("COUNT", "strict_no_pm1"), ("COUNT", "no_repeat"), ("RHYTHM_DET", "no_repeat")]:
            col = prepare_collapsed_sequences(
                aud.retained, alph, mode, include_zero_var=aud.zero_var_only_rhythm
            )
            res = evaluate_order_stats(
                col, alph, mode, block=10, n_shuf=args.n_shuf, seed=DEFAULT_SEED, workers=args.workers
            )
            rev = evaluate_time_reversibility(col, n_rev=args.n_rev, seed=DEFAULT_SEED)
            print(fmt_order_line(f"{label} | {alph} {mode}", res))
            print(fmt_rev_line(f"{label} | {alph} {mode} T_asym", rev))

    # S28V 2018-2020 split by Dominica (DOM + blank DSWP18) vs non-DOM islands
    print("\n  S28V 2018-2020 split by LocName (island) & SGUnit-labeled (DSWP/DOM) vs multi-island survey:")
    dom_recs = [r for r in s28v_1820_recs if r.meta["loc"] in ("DOM", "")]
    nondom_recs = [r for r in s28v_1820_recs if r.meta["loc"] not in ("DOM", "")]
    sg_pop_recs = [r for r in s28v_1820_recs if r.meta["sgunit"] != ""]
    sg_empty_recs = [r for r in s28v_1820_recs if r.meta["sgunit"] == ""]
    for slabel, srecs in [
        ("S28V 2018-2020 DOM (+blank DSWP18)", dom_recs),
        ("S28V 2018-2020 Non-DOM islands (MAR/SLU/STV/GRN/GUA/MNT/ANT/STK)", nondom_recs),
        ("S28V 2018-2020 SGUnit-populated (known Dominica units)", sg_pop_recs),
        ("S28V 2018-2020 SGUnit-blank (multi-island FVUnit survey)", sg_empty_recs),
    ]:
        sseqs = build_s28v_seqs(srecs)
        saud = chronological_sort_audit(sseqs)
        for alph, mode in [("COUNT", "strict_no_pm1"), ("RHYTHM_DET", "no_repeat")]:
            col = prepare_collapsed_sequences(
                saud.retained, alph, mode, include_zero_var=saud.zero_var_only_rhythm
            )
            res = evaluate_order_stats(
                col, alph, mode, block=10, n_shuf=args.n_shuf, seed=DEFAULT_SEED, workers=args.workers
            )
            rev = evaluate_time_reversibility(col, n_rev=args.n_rev, seed=DEFAULT_SEED)
            print(fmt_order_line(f"{slabel} | {alph} {mode}", res))
            print(fmt_rev_line(f"{slabel} | {alph} {mode} T_asym", rev))

    # S28V 2018-2020 individual top islands & FVUnits (>= 3 retained days)
    print("\n  S28V 2018-2020 by individual LocName (islands with >=3 candidate days, COUNT strict_no_pm1):")
    for loc_val in sorted({r.meta["loc"] or "BLANK" for r in s28v_1820_recs}):
        sub_ret = [s for s in aud_s28v_1820.retained if s.seq_key.startswith(f"{loc_val}|")]
        if len(sub_ret) < 3:
            continue
        col = prepare_collapsed_sequences(sub_ret, "COUNT", "strict_no_pm1")
        res = evaluate_order_stats(
            col, "COUNT", "strict_no_pm1", block=10, n_shuf=args.n_shuf, seed=DEFAULT_SEED, workers=args.workers
        )
        print(fmt_order_line(f"S28V LocName={loc_val}", res))

    print("\n  S28V 2018-2020 by individual FVUnit (units with >=2 sequences after collapse, COUNT strict_no_pm1):")
    fv_groups: dict[str, list[CodaRecord]] = defaultdict(list)
    for r in s28v_1820_recs:
        fv_groups[r.meta["fvunit"] or "BLANK"].append(r)
    for fv_name in sorted(fv_groups):
        sseqs = build_s28v_seqs(fv_groups[fv_name])
        saud = chronological_sort_audit(sseqs)
        col = prepare_collapsed_sequences(saud.retained, "COUNT", "strict_no_pm1")
        if len(col) < 2:
            continue
        res = evaluate_order_stats(
            col, "COUNT", "strict_no_pm1", block=10, n_shuf=args.n_shuf, seed=DEFAULT_SEED, workers=args.workers
        )
        print(fmt_order_line(f"S28V FVUnit={fv_name}", res))

    # --- S5: RHYTHM_DET (no_repeat, BLOCK = 10 & BLOCK = 4) ---
    print("\n--- S5: RHYTHM_DET Alphabet (no_repeat, BLOCK = 10 & BLOCK = 4) ---")
    s5_res = {}
    for name, aud in primary_audits.items():
        col = prepare_collapsed_sequences(
            aud.retained, "RHYTHM_DET", "no_repeat", include_zero_var=aud.zero_var_only_rhythm
        )
        res = evaluate_order_stats(
            col,
            "RHYTHM_DET",
            "no_repeat",
            block=10,
            n_shuf=args.n_shuf,
            seed=DEFAULT_SEED,
            workers=args.workers,
            compute_l1o_lz=True,
        )
        s5_res[name] = res
        print(fmt_order_line(f"{name} (RHYTHM_DET B=10)", res))

        res_b4 = evaluate_order_stats(
            col,
            "RHYTHM_DET",
            "no_repeat",
            block=4,
            n_shuf=args.n_shuf,
            seed=DEFAULT_SEED,
            workers=args.workers,
            compute_l1o_lz=False,
        )
        print(fmt_order_line(f"{name} (RHYTHM_DET B=4)", res_b4))

    s5_pool = equal_collection_pool(s5_res)
    if not s5_pool["empty"]:
        print(
            f"\n  S5 EQUAL-COLLECTION POOL {s5_pool['collections']} (RHYTHM_DET B=10):\n"
            f"    ABA_pooled: obs={s5_pool['aba_obs']:.4f} null={s5_pool['aba_null']:.4f} "
            f"exc={s5_pool['aba_excess']:+.4f} z={s5_pool['aba_z']:+.2f} p={s5_pool['p_aba']:.4f} "
            f"| L1O_min={s5_pool['l1o_aba_min'][1]:+.4f} (-{s5_pool['l1o_aba_min'][0]})\n"
            f"    LZ_entropy: obs={s5_pool['lz_obs']:.4f} null={s5_pool['lz_null']:.4f} "
            f"gain={s5_pool['lz_gain']:+.4f} z={s5_pool['lz_z']:+.2f} p={s5_pool['p_lz']:.4f} "
            f"| L1O_min={s5_pool['l1o_lz_min'][1]:+.4f} (-{s5_pool['l1o_lz_min'][0]})\n"
            f"    Bigram_H2 : obs={s5_pool['h2_obs']:.4f} null={s5_pool['h2_null']:.4f} "
            f"gain={s5_pool['h2_gain']:+.4f} z={s5_pool['h2_z']:+.2f} p={s5_pool['p_h2']:.4f}"
        )

    # --- S6: Non-ABA Stripped Sequence Order Check & Lag-3 Return Check ---
    print("\n--- S6: Order Beyond A-B-A (Stripped Non-ABA vs Non-ABA Block Shuffles & Lag-3 Return) ---")
    print("  1) Lag-3 return (A-B-C-A) in Primary Test 1 (COUNT strict_no_pm1, B=10) & S5 (RHYTHM_DET, B=10):")
    for nm in ("S782M", "S28V_2018_2020", "S03"):
        l3_c = p1_results[nm]["lag3"]
        l3_r = s5_res[nm]["lag3"]
        print(
            f"    {nm}: COUNT lag3 obs={l3_c['obs']:.4f} null={l3_c['null_mean']:.4f} exc={l3_c['excess']:+.4f} p={l3_c['p']:.4f} | "
            f"RHYTHM_DET lag3 obs={l3_r['obs']:.4f} null={l3_r['null_mean']:.4f} exc={l3_r['excess']:+.4f} p={l3_r['p']:.4f}"
        )

    print("  2) Strictly A-B-A-stripped sequences vs A-B-A-forbidding block-10 shuffles:")
    s6_targets = [
        ("S782M", aud_s782m),
        ("S28V_2018_2020", aud_s28v_1820),
        ("S03", aud_s03),
        ("S19A by-Whale (whole-day)", aud_s19a_bw_day),
        ("S19A Focal==1 (whole-day)", aud_s19a_f1_day),
        ("S19A All-voices (whole-day)", aud_s19a_all_day),
    ]
    for alph, mode in [
        ("COUNT", "non_aba_strict_no_pm1"),
        ("RHYTHM_DET", "non_aba_no_repeat"),
    ]:
        print(f"  [{alph} | {mode} | BLOCK=10]:")
        for nm, aud in s6_targets:
            col = prepare_collapsed_sequences(
                aud.retained, alph, mode, include_zero_var=aud.zero_var_only_rhythm
            )
            res = evaluate_order_stats(
                col, alph, mode, block=10, n_shuf=args.n_shuf, seed=DEFAULT_SEED, workers=args.workers
            )
            print(fmt_order_line(nm, res))

    # =========================================================================
    # SECTION 7: FINAL SUMMARY
    # =========================================================================
    elapsed = time.monotonic() - t0
    print("\n" + "=" * 78)
    print(f"VERIFICATION COMPLETE IN {elapsed:.1f}s")
    print("=" * 78)
    print(f"Primary Test 1 (COUNT strict_no_pm1 B=10): {p1_verdict} — {p1_reason}")
    for grp_name in ("S19A by-Whale (whole-day)", "S19A Focal==1 (whole-day)"):
        v_nr, _ = decide_test_2_pair(
            t2a_store[f"{grp_name} | COUNT no_repeat"],
            t2a_store[f"{grp_name} | RHYTHM_DET no_repeat"],
        )
        v_sp, _ = decide_test_2_pair(
            t2a_store[f"{grp_name} | COUNT strict_no_pm1"],
            t2a_store[f"{grp_name} | RHYTHM_DET no_repeat"],
        )
        print(f"Primary Test 2a ({grp_name}): no_repeat={v_nr} | strict_no_pm1={v_sp}")
    for nm in ("S782M", "S28V_2018_2020", "S03"):
        v_nr, _ = decide_test_2_pair(
            t2b_store[f"{nm} | COUNT no_repeat"],
            t2b_store[f"{nm} | RHYTHM_DET no_repeat"],
        )
        v_sp, _ = decide_test_2_pair(
            t2b_store[f"{nm} | COUNT strict_no_pm1"],
            t2b_store[f"{nm} | RHYTHM_DET no_repeat"],
        )
        print(f"Primary Test 2b ({nm}): no_repeat={v_nr} | strict_no_pm1={v_sp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
