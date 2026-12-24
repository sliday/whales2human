"""Does a forecast count the very event it predicts?

A model that asks "does a call start at time t?" may use what happened before t, never the
start at t itself. This helper adds that start to the event table, rebuilds the inputs and
reports every value that moved. Standard library only, no recordings needed.

    from cutoff_check import check, sweep
    problems = check(build, events, target, query, tick=1, history=("own",))

build(events, query)  your own code: returns a dict of every input of the forecast, and the
                      prediction itself if you can. Leave out outcome labels and follow-up.
events                the table before the forecast, a list of dicts
target                the event the model predicts, placed exactly at the forecast time
query                 passed to build unchanged (voice, forecast time, fitted model, seed ...)
tick                  the smallest step of your clock, in the units of the table
history               names of the inputs that must react to a genuine earlier event, and still be there
cues                  {input: event}: events at the forecast time that your plan allows
later                 more events after the forecast time

See tools/cutoff-check.md. Run tools/test_cutoff_check.py for the worked examples.
"""
from collections import Counter

TIMES = ("start", "end")


def shift(event, by, times=TIMES):
    """The same event, moved in time."""
    return {k: v + by if k in times and v is not None else v for k, v in event.items()}


def moved(before, after):
    """Names of the values that differ. A missing name counts as different."""
    gone = object()
    return [k for k in sorted(set(before) | set(after)) if before.get(k, gone) != after.get(k, gone)]


def check(build, events, target, query, *, tick, history=(), cues=None, later=(), times=TIMES):
    """List of (case, input, value before, value after). An empty list means that no case failed."""
    if not tick > 0:
        raise ValueError("tick must be positive")
    events, cues, out = list(events), dict(cues or {}), []
    base = dict(build(list(events), query))
    unknown = [k for k in (*history, *cues) if k not in base]
    if unknown:
        raise ValueError(f"build returns no input named {unknown}")

    def same(case, extra, ref=base, table=events):
        now = dict(build([*table, *extra], query))
        out.extend((case, k, ref.get(k), now.get(k)) for k in moved(ref, now))

    same("the predicted event at the forecast time", [target])
    same("the predicted event one tick later", [shift(target, tick, times)])
    if later:
        same("later events", list(later))
    early = dict(build([*events, shift(target, -tick, times)], query))
    out.extend(("an event one tick earlier is not seen", k, base[k], early.get(k))
               for k in history if k not in early or early[k] == base[k])
    for k, cue in cues.items():
        table = [*events, cue]
        seen = dict(build(list(table), query))
        if k not in seen or seen[k] == base[k]:
            out.append(("an allowed cue at the forecast time is not seen", k, base[k], seen.get(k)))
        same("the predicted event beside an allowed cue", [target], seen, table)
    return out


def sweep(build, cases, **options):
    """Run check on many (events, target, query). Returns (number of cases, Counter of (case, input)).

    Use times that look like your own. With times kept as fractions, a rounding step can hide
    the predicted event in some cases and count it in others."""
    n, found = 0, Counter()
    for events, target, query in cases:
        n += 1
        found.update({(case, k) for case, k, _, _ in check(build, events, target, query, **options)})
    return n, found


def report(problems):
    return "\n".join(f"{case}: {k} {a} -> {b}" for case, k, a, b in problems) or "no problem found"
