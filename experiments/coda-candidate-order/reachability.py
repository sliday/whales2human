"""Post hoc reachability within the frozen 10-second window."""

from collections import defaultdict

from score import FITS, LEGS, MARGINS, bounds, load, np, opportunities


HORIZON = 10


def main():
    parent, array, calls = load()
    samples = [parent.positions(calls, array, *fit) for fit in FITS]
    # The two hydrophone paths and their midpoint are Lipschitz in arc length.
    # Because the array is slower than sound, increasing the lag can only
    # improve the compatibility inequality, even when using quantile bounds.
    speed = np.diff(array.arc) / (60 * np.diff(array.T))
    assert np.max(speed) < 1000 * parent.SOUND
    rows = defaultdict(list)
    for leg in LEGS:
        for sender, cue, candidates in opportunities(parent, calls, leg, False, defaultdict(int)):
            for _, recipient, mark in candidates:
                observed = max(high for _, high in bounds(parent, array, samples, sender, cue, recipient, mark))
                at_horizon = max(
                    high for _, high in bounds(parent, array, samples, sender, cue, recipient, cue + HORIZON)
                )
                rows[leg, sender, recipient].append((observed, at_horizon))
    print("| Leg | Cue → candidate | Marks | Min observed requirement (s), 0.25 / 0.50 | Min requirement at 10 s (s), 0.25 / 0.50 | Reachable within 10 s, 0.25 / 0.50 |")
    print("| --- | --- | ---: | ---: | ---: | ---: |")
    for (leg, sender, recipient), values in sorted(rows.items()):
        observed_min = " / ".join(f"{min(observed for observed, _ in values) + margin:.2f}" for margin in MARGINS)
        window_min = " / ".join(f"{min(window for _, window in values) + margin:.3f}" for margin in MARGINS)
        reachable = " / ".join(str(sum(window + margin <= HORIZON for _, window in values)) for margin in MARGINS)
        print(f"| {leg} | {sender} → {recipient} | {len(values)} | {observed_min} | {window_min} | {reachable} |")


if __name__ == "__main__":
    main()
