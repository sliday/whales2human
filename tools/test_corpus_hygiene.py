"""Offline synthetic test suite for tools/check_corpus_hygiene.py.

Usage:
    python3 -I tools/test_corpus_hygiene.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().with_name("check_corpus_hygiene.py")


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-I", str(TOOL), *args], capture_output=True, text=True, check=False)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        # 1. S19A synthetic test: Hebrew month date on sw090a vs numeric date on sw090b hides cross-tag duplicate from raw Date
        s19a = root / "s19a.csv"
        s19a.write_text(
            "Tag,Date,nClicks,ICI1,ICI2,guy_coda_type\n"
            "sw090a,31-מרץ-2015,3,0.100,0.200,3R\n"
            "sw090b,31-03-2015,3,0.101,0.199,3R\n"
            "sw090a,31-מרץ-2015,3,0.005,0.200,-NOISE\n",
            encoding="utf-8",
        )
        r1 = run(["--corpus", "s19a", str(s19a), "--json"])
        assert r1.returncode == 0, r1.stderr
        d1 = json.loads(r1.stdout)
        assert d1["rows"] == 3
        assert d1["non_ascii_date_rows"] == 2
        assert d1["bad_or_short_ici_rows"] == 1
        assert d1["unclassified_type_rows"] == 1
        assert d1["cross_tag_dup_rows_by_tag_day"] == 2
        assert d1["cross_tag_dup_rows_by_raw_date"] == 0
        assert d1["cross_tag_dup_rows_missed_by_raw_date"] == 2

        # 2. S02 synthetic test: malformed date, impossible calendar date (2024-02-30), #N/A clan, short ICI, near-duplicate
        s02 = root / "s02.csv"
        s02.write_text(
            "clan_name,coda_type,date,nclicks,ICI1,ICI2\n"
            "REG,3R,2014-05-01,3,0.100,0.200\n"
            "REG,3R,2014-05-01,3,0.101,0.201\n"
            "#N/A,3R,bad-date,3,0.150,0.250\n"
            "REG,3R,2024-02-30,3,0.160,0.260\n"
            "FP,-NOISE,2014-05-02,3,0.001,0.250\n",
            encoding="utf-8",
        )
        r2 = run(["--corpus", "s02", str(s02), "--json"])
        assert r2.returncode == 0, r2.stderr
        d2 = json.loads(r2.stdout)
        assert d2["rows"] == 5
        assert d2["bad_date_rows"] == 2
        assert d2["missing_or_na_clan_rows"] == 1
        assert d2["missing_or_unclassified_type_rows"] == 1
        assert d2["bad_or_short_ici_rows"] == 1
        assert d2["near_dup_rows_within_date_clan_nclicks"] == 1

        # 3. S01 dialogue synthetic test: missing TsTo and Whale, duplicate, optional CodaType with 5-NOISE
        s01 = root / "s01.csv"
        s01.write_text(
            "REC,nClicks,ICI1,ICI2,TsTo,Whale,CodaType\n"
            "sw14_01,3,0.120,0.220,10.5,1,1+1+3\n"
            "sw14_01,3,0.121,0.219,12.0,2,1+1+3\n"
            "sw14_01,3,0.150,0.250,,,5-NOISE\n",
            encoding="utf-8",
        )
        r3 = run(["--corpus", "s01", str(s01), "--json"])
        assert r3.returncode == 0, r3.stderr
        d3 = json.loads(r3.stdout)
        assert d3["rows"] == 3
        assert d3["missing_tsto_rows"] == 1
        assert d3["missing_whale_rows"] == 1
        assert d3["unclassified_type_rows"] == 1
        assert d3["near_dup_rows_within_rec_nclicks"] == 1

        # 4. S01 DominicaCodas synthetic test: realistic 5-NOISE / 10-NOISE labels, mixed dd/mm/yyyy & dd-mm-yyyy dates, impossible date, short ICI
        s01c = root / "DominicaCodas.csv"
        s01c.write_text(
            "codaNUM2018,Date,nClicks,ICI1,ICI2,CodaType\n"
            "1,04/03/2005,3,0.200,0.210,3R\n"
            "2,02-03-2015,3,0.200,0.210,5-NOISE\n"
            "3,31/02/2015,3,0.005,0.210,10-NOISE\n"
            "4,,3,0.200,0.210,i\n",
            encoding="utf-8",
        )
        r4 = run(["--corpus", "s01-codas", str(s01c), "--json"])
        assert r4.returncode == 0, r4.stderr
        d4 = json.loads(r4.stdout)
        assert d4["rows"] == 4
        assert d4["missing_date_rows"] == 1
        assert d4["bad_date_rows"] == 1
        assert d4["date_formats"] == {"dd-mm-yyyy": 1, "dd/mm/yyyy": 1}
        assert d4["mixed_date_formats"] is True
        assert d4["noise_suffix_rows"] == 2
        assert d4["unclassified_type_rows"] == 3
        assert d4["bad_or_short_ici_rows"] == 1

        # 5. Fail-closed checks: --verify-sha mismatch, missing file, missing required columns (including TsTo/Whale on S01)
        r_sha = run(["--corpus", "s19a", str(s19a), "--verify-sha"])
        assert r_sha.returncode == 1 and "SHA-256 mismatch" in r_sha.stderr, r_sha.stderr

        r_miss = run(["--corpus", "s02", str(root / "does_not_exist.csv")])
        assert r_miss.returncode == 1 and "file not found" in r_miss.stderr, r_miss.stderr

        bad_cols = root / "bad.csv"
        bad_cols.write_text("REC,nClicks,ICI1\nsw14_01,2,0.120\n", encoding="utf-8")
        r_col = run(["--corpus", "s01", str(bad_cols)])
        assert r_col.returncode == 1 and "missing required columns" in r_col.stderr and "TsTo" in r_col.stderr and "Whale" in r_col.stderr, r_col.stderr

    print("All check_corpus_hygiene tests passed.")


if __name__ == "__main__":
    main()
