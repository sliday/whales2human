"""Links the source files under every name the sampled programs use. Nothing is copied.

    python3 layout.py OUT --s01 FOLDER --s06 FOLDER --s19a FILE --s160w FILE --s429c FILE

FOLDER for S01 holds sperm-whale-dialogues.csv and DominicaCodas.csv, for S06 the 24 *prh*.mat files.
S19A is dswp-2014-2016-retagged-maor-2025.csv, S160W Supplementary_data.Rdata, S429C clall.txt."""
import argparse
from pathlib import Path

a = argparse.ArgumentParser(); a.add_argument("out")
for k in ("s01", "s06", "s19a", "s160w", "s429c"): a.add_argument("--" + k, required=True)
a = a.parse_args(); out = Path(a.out)
retag, table = Path(a.s19a), "dswp-2014-2016-retagged-maor-2025.csv"


def link(name, source):
    p = out / name; p.parent.mkdir(parents=True, exist_ok=True)
    if not source.exists(): raise SystemExit(f"missing: {source.name}")
    if not p.is_symlink(): p.symlink_to(source.resolve())


for n in ("sperm-whale-dialogues.csv", "DominicaCodas.csv"):
    link("S01/" + n, Path(a.s01, n)); link(n, Path(a.s01, n))
link("dialogues.csv", Path(a.s01, "sperm-whale-dialogues.csv"))
for n in ("S01/" + table, "S19A/" + table, "S19A/retag.csv", table, "retag.csv", "retagged.csv", "roles.csv"): link(n, retag)
for p in sorted(Path(a.s06).glob("*prh*.mat")): link("S06/" + p.name, p); link(p.name, p)
for n in ("S160W/Supplementary_data.Rdata", "Supplementary_data.Rdata"): link(n, Path(a.s160w))
for n in ("S429C/clall.txt", "clall.txt"): link(n, Path(a.s429c))
