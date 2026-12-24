"""Reproducible checks for discoveries/other-whales.md (T-1574).

Usage:
  1) Zero-download replay from committed tables (reproduces every number on the page):
       python3 experiments/blue-pitch/score.py --from-tables experiments/blue-pitch/daily.csv experiments/blue-pitch/spacing_1s.csv
  2) Full replay from OpenWhale calls.parquet (SHA-256 8b7571ddb8307716c62b029416ec18ce5d9c7b6274f1c219b9c8b1c04f939c31):
       python3 experiments/blue-pitch/score.py /path/to/calls.parquet

Dependencies: numpy, pandas (plus pyarrow when reading calls.parquet).
"""
import sys
import numpy as np
import pandas as pd

T_CRIT_95 = {9: 2.262157, 10: 2.228139}


def ols_with_ci(years: np.ndarray, means: np.ndarray):
    slope, intercept = np.polyfit(years, means, 1)
    n = len(years)
    resid = means - (slope * years + intercept)
    se = float(np.sqrt(np.sum(resid ** 2) / (n - 2) / np.sum((years - years.mean()) ** 2)))
    t_crit = T_CRIT_95[n - 2]
    without = [float(np.polyfit(np.delete(years, i), np.delete(means, i), 1)[0]) for i in range(n)]
    return float(slope), float(slope - t_crit * se), float(slope + t_crit * se), min(without), max(without)


def doy_adjusted_slope(days_df: pd.DataFrame, col: str) -> float:
    sub = days_df.dropna(subset=[col]).copy()
    X = np.column_stack([np.ones(len(sub)), sub["year"].to_numpy(float), sub["doy"].to_numpy(float)])
    beta = np.linalg.lstsq(X, sub[col].to_numpy(float), rcond=None)[0]
    sub["adj"] = sub[col] - beta[2] * (sub["doy"] - sub["doy"].mean())
    ym = sub.groupby("year")["adj"].mean()
    return float(np.polyfit(ym.index.to_numpy(float), ym.to_numpy(float), 1)[0])


def report_from_daily(daily: pd.DataFrame):
    for label, c_col, m_col, e_col in (
        ("score >= 2.0", "calls_s2", "mean_hz_s2", "edge_s2"),
        ("score >= 3.0", "calls_s3", "mean_hz_s3", "edge_s3"),
    ):
        so = daily[(daily["month"].isin([9, 10])) & (daily[c_col] > 0)]
        ym = so.groupby("year")[m_col].mean()
        years, means = ym.index.to_numpy(float), ym.to_numpy(float)
        sl, lo, hi, l_min, l_max = ols_with_ci(years, means)
        sl_doy = doy_adjusted_slope(so, m_col)
        n_calls = int(so[c_col].sum())
        n_edge = int(so[e_col].sum())
        print(
            f"Sep-Oct {label}: {n_calls:,} calls on {len(so)} days across {len(years)} years "
            f"(2024 has 0 Sep-Oct recordings), slope {sl:.3f} Hz/yr "
            f"(OLS 95% t-CI across {len(years)} yrs [{lo:.3f}, {hi:.3f}], "
            f"leave-one-year-out [{l_min:.3f}, {l_max:.3f}], DOY-adj {sl_doy:.3f} Hz/yr, "
            f"at 39.5/47.5 Hz edges {n_edge}/{n_calls} = {n_edge / n_calls:.2%})"
        )
        print("  " + ", ".join(f"{int(y)} {m:.2f}" for y, m in zip(years, means)))

        all_m = daily[daily[c_col] > 0]
        ym_all = all_m.groupby("year")[m_col].mean()
        for lbl, idx in (("incl 2024 (12 yrs)", ym_all.index), ("excl 2024 (11 yrs)", ym_all.index.drop(2024))):
            s_a, lo_a, hi_a, _, _ = ols_with_ci(idx.to_numpy(float), ym_all.loc[idx].to_numpy(float))
            print(f"  All-months {label} {lbl}: {s_a:.3f} Hz/yr (OLS 95% t-CI [{lo_a:.3f}, {hi_a:.3f}])")


def report_spacing(sp_df: pd.DataFrame):
    for sp, col in (("blue", "blue_gaps"), ("fin", "fin_gaps")):
        h = sp_df[col].to_numpy(int)
        top5 = [(int(b), int(h[b])) for b in (np.argsort(h[5:])[::-1][:5] + 5)]
        print(f"Spacing {sp} (total gaps <200 s = {int(h.sum()):,}): top 1 s bins (lag_s, count) = {top5}")


def run_from_tables(daily_path: str, spacing_path: str):
    report_from_daily(pd.read_csv(daily_path))
    report_spacing(pd.read_csv(spacing_path))


def run_from_calls(path: str):
    calls = pd.read_parquet(path)
    calls["when"] = pd.to_datetime(calls["time_utc"], utc=True)
    calls["year"] = calls["when"].dt.year
    calls["month"] = calls["when"].dt.month
    calls["doy"] = calls["when"].dt.dayofyear
    calls["date"] = calls["when"].dt.strftime("%Y-%m-%d")
    calls["at_edge"] = ((calls["start_pitch_hz"] <= 39.5) | (calls["start_pitch_hz"] >= 47.5)).astype(int)

    blue = calls[calls["species"] == "blue"]
    d2 = blue[blue["match_score"] >= 2.0].groupby(["date", "year", "month", "doy"]).agg(
        calls_s2=("start_pitch_hz", "count"), mean_hz_s2=("start_pitch_hz", "mean"), edge_s2=("at_edge", "sum")
    ).reset_index()
    d3 = blue[blue["match_score"] >= 3.0].groupby(["date", "year", "month", "doy"]).agg(
        calls_s3=("start_pitch_hz", "count"), mean_hz_s3=("start_pitch_hz", "mean"), edge_s3=("at_edge", "sum")
    ).reset_index()
    daily = pd.merge(d2, d3, on=["date", "year", "month", "doy"], how="outer").sort_values("date")
    for col in ("calls_s2", "edge_s2", "calls_s3", "edge_s3"):
        daily[col] = daily[col].fillna(0).astype(int)
    report_from_daily(daily)

    sp_rows = {"lag_s": np.arange(200)}
    for sp in ("blue", "fin"):
        x = calls[calls["species"] == sp].sort_values("when")
        dt = x["when"].diff().dt.total_seconds().to_numpy()
        dt = dt[(dt > 0) & (dt < 200)]
        h, _ = np.histogram(dt, np.arange(0, 201))
        sp_rows[f"{sp}_gaps"] = h
    report_spacing(pd.DataFrame(sp_rows))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--from-tables":
        run_from_tables(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 2:
        run_from_calls(sys.argv[1])
    else:
        raise SystemExit("Usage: score.py <calls.parquet> | score.py --from-tables <daily.csv> <spacing_1s.csv>")
