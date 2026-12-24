# S09 wideband decisive rows (`T-2110`)

Compact audio-free tables for offline `--from-rows` replay of [`experiments/s09_wideband_hear.py`](../s09_wideband_hear.py) and [`experiments/s09_wideband_hear_check.py`](../s09_wideband_hear_check.py) across all `19` pinned blind `S09` dates (development date `2023-12-15` strictly excluded). No raw audio or click waveforms are redistributed.

## Source attribution and license

- **Original dataset:** [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) — Rychen et al. (2026), ETH Zürich, `doi:10.3929/ethz-b-000722140`, released under **CC BY 4.0**.
- **Redistributed source subset (rounded):** `buoy_tracks.csv.gz` contains the `1 Hz` Cartesian buoy tracks `(x, y, z)` for all `19` pinned `240 s` slices from `S09` `tracks.npz`, rounded to `4` decimal places (`0.1 mm`), redistributed under S09's CC BY 4.0 license for offline `H3`/`H4` 3D multilateration and baseline verification.
- **Derived click, track, and feature tables:** `dates_meta.json`, `sw_clicks_{2023a,2023b,2023c,2024}.csv.gz`, `partner_timestamps.csv.gz`, and `partner_features_{2023a,2023b,2023c,2024}.csv.gz` are derived by `experiments/s09_wideband_hear.py` from the `90` SHA-256-pinned `100 kHz` slices (`experiments/s09-wideband-slices.sha256`).

## Scope of offline `--from-rows` verification

Offline `--from-rows` replay independently verifies QR `[1, f, f^2]` absorption projection, inter-buoy click matching, 3D hyperbolic multilateration, `SHORT`/`MEDIUM`/`LONG` pair construction, leave-one-date-out logistic modeling, exact `2^N` sign-flip tests, `S1–S10`, and `P1–P5` against the frozen `experiments/s09-wideband-hear.json` (with `pinned_slices_verified = 0`, `n_dates_loaded = 19`). It takes `tau`, whale track assignments, `n_coh`, and extracted click spectral/amplitude/IPI features from these tables without re-running raw-audio filtering, peak detection, or tetrahedral TDOA estimation (which require the full external `100 kHz` slices).
