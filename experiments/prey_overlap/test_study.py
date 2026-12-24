"""Artificial examples for the opportunity and nesting controls, not observations."""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))


class Study(unittest.TestCase):
    def test_seeded_panel_order(self):
        from unittest.mock import patch

        import study as s
        import verify
        expected = [('241', '244', '255', '259'), ('182', '186', '199')]
        records = [(None, g, {}) for panel in expected for g in reversed(panel)]
        with (patch.object(s.landing, 'records', return_value=records),
              patch.object(s, 'primary') as primary, patch.object(s, 'secondary'),
              patch('builtins.print')):
            s.main(None)
        self.assertEqual([tuple(call.args[0]) for call in primary.call_args_list], expected)
        self.assertEqual([tuple(a[5:8] for a, b in pairs) for _, _, pairs in verify.FILES], expected)

    def test_mask_breaks_run_and_clocks_rebuild(self):
        import study as s
        x = np.arange(11)
        z = np.where(x == 5, 99., np.where(x % 2 == 0, 100., 150.))
        a = s.landing.Track(x * 600, x, z, x % 2)
        b = s.landing.Track(x * 600 + 240, x, 150. + x, x % 2)
        spans, counts = s.join(a, b, 0)
        self.assertEqual(spans, [(0, 0, 4), (6, 6, 4)])
        self.assertEqual(counts['shallow'], 2)
        self.assertEqual(s.join(a, b, 20)[0], [(1, 0, 3), (6, 5, 4)])
        out, phase, null = s.measure(a, b, spans[0], True)
        self.assertAlmostEqual(out[4], 0.)
        self.assertFalse(phase)
        self.assertEqual(len(null), 16)

    def test_support_not_pooled_and_phase_gate(self):
        import study as s
        scores = {g: np.full(9, .06) for g in ('241','244','255','259')}
        counts = {g: (2, 1) for g in scores}
        self.assertEqual(s.verdict(scores, counts, [scores, scores], .01), 'lead')
        counts['241'] = (1, 1)
        self.assertEqual(s.verdict(scores, counts, [scores, scores], .01), 'inconclusive')
        counts['241'] = (2, 1)
        for x in scores.values():
            x[6] = 0
        self.assertEqual(s.verdict(scores, counts, [scores, scores], .01), 'mixed')
        scores['244'][4] = -1
        self.assertEqual(s.verdict(scores, counts, [scores, scores], .01), 'failed')

    def test_lock_cut_and_check_both_future_minutes(self):
        import study as s
        x = np.arange(7)
        a = s.landing.Track(x*600, x+10, np.full(7, 400.), np.array([0,0,1,0,0,0,0]))
        b = s.landing.Track(x*600, x+20, np.array([210,210,210,210,260,300,310.]),
                            np.array([1,0,0,0,1,1,0.]))
        tab, why = s.approaches('999', {'aa': a, 'bb': b}, False)
        self.assertEqual(why['scored'], 1)
        self.assertEqual(tuple(tab.iloc[0][['ar','br','cue','prior','pre','reach','start','near']]),
                         (12,24,1,0,1,False,True,True))
        b.marks[5] = 0
        tab, _ = s.approaches('999', {'aa': a, 'bb': b}, False)
        self.assertFalse(tab.near.any())
        b.marks[5] = np.nan
        tab, why = s.approaches('999', {'aa': a, 'bb': b}, False)
        self.assertTrue(tab.empty)
        self.assertEqual(why['flags1'], 1)

    def test_crossed_run_preserves_each_profile(self):
        import swap
        a = (np.array([200,200,500,500]), np.array([1,1,0,0.]), np.zeros(4))
        b = tuple(np.repeat(y, 2) for y in a)
        flip = (b[0], 1 - b[1], b[2])
        np.testing.assert_allclose(swap.block(a, b), [2,2,1,.5])
        np.testing.assert_allclose(swap.block(a, flip), [-2,-2,0,-.5])
        offsets = swap.all_shifts([a, a], [b, flip])
        np.testing.assert_allclose(offsets, [[0,0,.5,0]]*2)

    def test_reference_handles_non_square_profile(self):
        import verify
        left = [(x, x, int(x == 100)) for x in [100, 100, 300, 300]]
        right = [(x, x, int(x == 400)) for x in [200, 200, 200, 400, 400]]
        # Within 100 m: 100 vs 400 no; 100 vs 200 yes; 300 vs either yes.
        stats = verify.independent(left, right)
        np.testing.assert_allclose(stats[:5], [0, 1, 1, 1, -1])
        self.assertAlmostEqual(stats[6], -1.)

    def test_nearest(self):
        import study as s
        self.assertEqual(s.nearest(300, 0), 0)
        self.assertEqual(s.nearest(301, 0), 1)
        self.assertEqual(s.nearest(-300, 0), -1)
        self.assertEqual(s.nearest(1801, 1), 3)

    def test_all_close_is_not_enrichment(self):
        import study as s
        flags = np.array([0., 0., 1., 1.])
        k = np.ones((4, 4))
        m = s.profiles(k, flags, flags)
        np.testing.assert_allclose(m[:4], 1)
        self.assertAlmostEqual(m[4], 0.)
        np.testing.assert_allclose(s.rotations(k, flags, flags), 0.)

    def test_opposite_layers_and_phase(self):
        import study as s
        a = np.array([1., 1., 0., 0.])
        k = (a[:, None] == a).astype(float)
        self.assertAlmostEqual(s.profiles(k, a, a)[4], 2.)
        self.assertAlmostEqual(s.profiles(k, a, 1-a)[4], -2.)
        flat = s.rotations(k, a, a)
        exact = [s.profiles(k, np.roll(a, i), np.roll(a, j))[4]
                 for i in range(4) for j in range(4)]
        np.testing.assert_allclose(flat, exact)
        np.testing.assert_allclose(s.weights(a, np.array([11, 20, -11, -20])), 0)
        np.testing.assert_allclose(s.weights(a, np.array([10, -10, 1, -2])), [.5, .5, -.5, -.5])

    def test_match_uses_smaller_cell(self):
        import study as s
        # First cell contrast 1 weight 1. Second contrast -1 weight 2.
        tab = pd.DataFrame({'b': ['a']*6 + ['z'], 'sign': [1]*2 + [-1]*5,
                            'prior': 0, 'reach': 0, 'cue': [1, 0, 1, 1, 0, 0, 1],
                            'near': [1, 0, 0, 0, 1, 1, 0]})
        mass, cells, rows, difference = s.match(tab, 'near')
        self.assertEqual((mass, cells, rows), (3, 2, 6))
        self.assertAlmostEqual(difference, -1/3)
        self.assertTrue(np.isnan(s.match(tab[tab.cue == 1], 'near')[-1]))


if __name__ == '__main__':
    unittest.main()
