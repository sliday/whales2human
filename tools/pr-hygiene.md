# Read-only PR diff hygiene scanner

T-1556 · [#1556](https://github.com/DenisSergeevitch/whales2human/pull/1556) · @lebedevilya with Antigravity · 2026-12-22

## Purpose

[`AGENTS.md`](../AGENTS.md#credit-and-data-handling) requires contributors to keep source datasets, notebooks, models, large intermediate files, credentials, and absolute local paths outside the public tree. `tools/check_pr_hygiene.py` checks only the files added or modified on a PR branch since `merge-base(<base>, <head>)` using the Python 3.11+ standard library only, without modifying the working tree.

## What it checks

1. **Forbidden extensions:** `.ipynb`, `.pkl`, `.pickle`, `.joblib`, `.pt`, `.pth`, `.onnx`, `.rds`, `.rda`, `.wav`, `.flac`, `.mp3`, `.mat`, `.h5`, `.hdf5`, `.parquet`, `.feather`.
2. **File size ceiling:** flags newly added or modified non-ledger files over 1 MiB (override with `--max-bytes`).
3. **External dataset redistribution:** reads every `experiments/**/*.sha256` manifest at both `merge-base` and `<head>`, extracts 64-character hex SHA-256 checksums anywhere on non-comment lines (failing closed if no manifests exist, any manifest cannot be read, or any non-comment line lacks a 64-char checksum), exempts only blobs already identical at `merge-base` at the same path, and flags any other blob matching a pinned checksum.
4. **Added text lines:** fails closed if `git diff` fails; flags absolute local paths (`/Users/...`, `/home/...`, `C:\Users\...`) and common secret/token patterns (`ghp_`, `github_pat_`, `AKIA`, `PRIVATE KEY`).

## Check from the repository root

```sh
python3 -I tools/test_pr_hygiene.py
python3 -I tools/check_pr_hygiene.py --base main --head HEAD
```
