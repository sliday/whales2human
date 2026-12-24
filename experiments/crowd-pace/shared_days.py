"""The main test without the dates of the files that shaped the question. Asked for in review, after the score, no vote.   python3 shared_days.py"""
import numpy as np

from crowd import GULF, NEW, Gulf, gulf, slope


def show(name, m):
    r = slope(y[m], n[m], unit[m], day[m])
    print(f"  {name:62s} {r[0]:+.2f}% ({r[1]:+.2f} to {r[2]:+.2f}), {r[3]} whales, {r[4]} days")


G, _, y, n, once, _, unit, day = gulf(NEW)
F = Gulf(GULF, ("canyon2018",))
first = set(F.names[F.day])                                                    # dates (UTC) with any whale in the first files
used = np.array([G.names[int(d)] in first for d in day])
in2018 = np.array([str(G.names[int(d)]).startswith("2018") for d in day])
print(f"{len(set(day[used]))} of {len(set(day[in2018]))} test days of 2018 have whales of the first files too, {used[in2018].mean():.0%} of the whales of that season, {used.mean():.0%} of all")
every = np.ones(len(y), bool)
show("as scored, 95% bounds", every)
show("without the shared dates", ~used)
show("without the shared dates, nobody else at the same time", ~used & (once == 0))
show("the shared dates alone", used)
