"""Historical #2098 regression cases at 33b8d39, before and after inputs.patch."""
import sys
import unittest
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(sys.argv.pop(1)).resolve()))
    from cutoff_check import check


def faulty_builder(events, t):
    own = sum(e["voice"] == "B" and t - 60 < e["start"] < t for e in events)
    cue = any(e["voice"] == "A" and e["start"] == t for e in events)
    result = {"own": own, "cue": cue}
    if own == 3:
        del result["own"]
    if cue:
        del result["cue"]
    return result


class MissingInputs(unittest.TestCase):
    def run_check(self, **options):
        prior = [{"voice": "B", "start": s} for s in (50, 75)]
        return check(faulty_builder, prior, {"voice": "B", "start": 100}, 100,
                     tick=1, **options)

    def test_earlier_event_drops_history(self):
        findings = self.run_check(history=("own",))
        self.assertEqual([x[1] for x in findings], ["own"])

    def test_allowed_cue_drops_input(self):
        findings = self.run_check(cues={"cue": {"voice": "A", "start": 100}})
        self.assertEqual([x[1] for x in findings], ["cue"])


if __name__ == "__main__":
    unittest.main()
