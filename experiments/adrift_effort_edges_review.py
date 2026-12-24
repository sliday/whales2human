"""Post hoc count of ADRIFT annotations outside the scored full-hour edges."""

import argparse
from collections import Counter
from pathlib import Path
from runpy import run_path


def count(folder):
    check = run_path(str(Path(__file__).with_name("adrift_effort_edges_check.py")))
    raw, intervals, masks = check["read"](folder)
    effort = check["table"](raw["pmBinClick_adrift"])
    if effort != check["table"](raw["pmBinSlow_adrift"]):
        raise ValueError("inconsistent effort")
    endpoints = check["endpoints"]
    regular = endpoints(r for r in intervals if (r["species"], r["call"]) == ("Pm", "Clicks"))
    hour = check["HOUR"]
    result = {1: Counter(), -1: Counter()}
    for drift, _, direction, start, neighbor, *_ in check["case_rows"](effort, regular, endpoints(masks)):
        counts = result[direction]
        counts["cases"] += 1
        events = regular.get(drift, ())
        if direction == 1:
            counts["entrance_spans"] += sum(left < start < right for left, right in events)
        if neighbor != "incomplete":
            continue
        counts["partial_neighbors"] += 1
        lo = start - direction * hour
        hi = lo + hour
        if direction == 1:
            counts["starts_in_partial"] += sum(lo <= left < hi for left, _ in events)
        else:
            counts["ends_in_partial"] += sum(lo < right <= hi for _, right in events)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_dir", type=Path)
    result = count(parser.parse_args().data_dir)
    for direction, label in ((1, "entrance"), (-1, "exit")):
        print(label, dict(result[direction]))


if __name__ == "__main__":
    main()
