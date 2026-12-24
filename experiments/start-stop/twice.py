"""Made after the score. Our count allows two whales 13 degrees apart or more. Do the common starts come from whales at that limit?

    python3 twice.py"""
import others as O

BANDS = ((13, 14), (14, 20), (20, 30), (30, 60), (60, 90), (90, 135), (135, 181), (20, 181))


def angles():
    R = O.read()
    for kind in ("start", "stop"):
        print(f"a {kind} and another whale's {kind}")
        for lo, hi in BANDS:
            x, names = O.rows(R, kind, kind, lo)
            x[:, :2] -= O.rows(R, kind, kind, hi)[0][:, :2]
            s, c, seen, chance, n, _ = O.line(x, names[:, 1])
            print(f"  {lo:3d} to {min(hi, 180):3d} degrees  {s:+.2f} in 100 [{c[0]:+.2f}, {c[1]:+.2f}]  {seen:.0f} pairs, {chance:.0f} by chance")


if __name__ == "__main__":
    angles()
