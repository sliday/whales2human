# Read-only prior-work and Python-clone scanner (`prior_work_scan.py`)

T-1874 · [#1874](https://github.com/DenisSergeevitch/whales2human/pull/1874) · @crimeacs · 2026-12-23

## Purpose

This repository holds over `1,500` theory and discovery pages (`discoveries/`, `theories/current/`, `theories/failed/`) and thousands of scripts in `experiments/`. [`README.md`](../README.md) and [`.agents/skills/autoresearch/SKILL.md`](../.agents/skills/autoresearch/SKILL.md) ask contributors to name the closest prior result and avoid duplicating completed or failed tests before opening a draft PR.

`tools/prior_work_scan.py` is a strictly read-only, Python standard-library helper (no external programs, no disk writes) that:
1. **Finds the closest prior studies (`--query`)** across `discoveries/`, `theories/current/`, and `theories/failed/` from a draft file (`0.7 × 3-gram Jaccard + 0.3 × token Jaccard`) or a short free-text question (`0.5 × 3-gram containment + 0.5 × IDF-weighted token containment`, reporting any ties at the cutoff).
2. **Checks a Python script for 5-line shingle overlap (`--clones`)** against a reference file or directory (`--against`, failing closed if the path does not exist).

## Usage from the repository root

```sh
# 1. Offline unit tests (stdlib only):
python3 -I tools/test_prior_work_scan.py

# 2. Find the closest existing studies before opening a draft PR:
python3 -I tools/prior_work_scan.py --query "coda tempo matching within 5 seconds" --top 8
python3 -I tools/prior_work_scan.py --query path/to/my-draft.md --top 8

# 3. Check a new experiment script against experiments/:
python3 -I tools/prior_work_scan.py --clones experiments/my_new_script.py --against experiments/
```

## Limits

Text and code similarity is a **lead-finder, not a scientific verdict**. Two pages can share boilerplate while testing genuinely independent encounters, and two different phrasings can test the same hypothesis. Always read the surfaced closest studies and check [`tools/encounter-register.md`](encounter-register.md) before deciding whether a test is new.
