"""Boundary, sign, future-leakage and censoring tests on generated inputs."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import signal_side as a
import motion as m
import tracks
import run
import screen
import side_check


class Checks(unittest.TestCase):
    def test_direction(self):
        x = np.zeros((121,2))
        x[60,0],x[61,1] = 1.,1.
        self.assertAlmostEqual(a.delay(x), 1e6/120000)
        self.assertAlmostEqual(a.delay(x[:,::-1]), -1e6/120000)

    def test_echo(self):
        self.assertTrue(a.echo([1,2,3],[1.02,2.02,3.021]))
        self.assertFalse(a.echo([1,2,3],[1.02,2.02,3.022]))
        self.assertFalse(a.echo([1,2,3],[1.020,1.0201,3.02]))

    def test_roll(self):
        h = np.array([0.,1.,0.])
        self.assertEqual(a.classify(10,h,.5)[1],0)
        self.assertEqual(a.classify(10,h,1.)[1],1)
        self.assertEqual(a.classify(10,h,-1.)[1],-1)
        self.assertEqual(a.classify(25,h,1.)[1],0)
        self.assertEqual(a.classify(11,h,1.,0)[1],1)

    def test_wrap(self):
        self.assertAlmostEqual(m.wrap(-179-179),2)
        self.assertAlmostEqual(m.wrap(179+179),-2)
        self.assertAlmostEqual(m.loss(179,-179),4)

    def test_blind(self):
        p = np.array([-6,-3,-1,0,1,3,6])
        np.testing.assert_equal(m.reversal(p),(m.correction(p,1)+m.correction(p,-1))/2)
        np.testing.assert_equal(m.correction(p,-1),-m.correction(-p,1))

    def test_history_time(self):
        mdata = {k: np.zeros(400) for k in ["head","p","pitch","roll"]}
        prev, h = m.history(mdata,200)
        for x in mdata.values():
            x[211:] = np.nan
        after, z = m.history(mdata,200)
        np.testing.assert_equal(prev,after)
        self.assertEqual(h,z)
        self.assertTrue(np.isnan(m.heading(mdata,260)))

    def test_reserve_before_censor(self):
        d = {k:np.zeros(310) for k in ["head","p","pitch","roll"]}
        d["head"][259] = np.nan
        trials, counts = m.collect([a.Mark(j,"","",False,t,2,0.,())
                                   for j,t in enumerate((20.,22.))],d)
        self.assertEqual(trials,[])
        self.assertEqual(counts["spacing"],1)
        self.assertEqual(counts["later"],1)

    def test_partner_geometry(self):
        p = np.array([[-20.,0.],[-10,0],[0,0],[-10,90],[0,100]])
        for mirror in (1.,-1.):
            xy = p*[1.,mirror]
            self.assertEqual(tracks.paired_prediction(xy,5)[1]["conditional"],5*mirror)
            self.assertEqual(tracks.paired_prediction(xy,4)[1]["conditional"],0)
            self.assertEqual(tracks.paired_prediction(xy,2)[0],"prefix")
            self.assertEqual(tracks.paired_prediction(xy,5,2.)[0],"ambiguous_separation")
            self.assertEqual(tracks.paired_prediction(xy,5,3.)[0],"slow")

    def test_rotation(self):
        u = np.array([-1,1])
        ref = run.rotation(np.zeros(2),-5*u,u,5*u,[np.arange(2)])
        self.assertEqual(ref["upper"],.5)


class SignBounds(unittest.TestCase):
    def test_omission(self):
        xy = {"a":(-1,-19), "b":(0,-1), "c":(1,17), "skip":(.5,99)}
        np.testing.assert_allclose(side_check.calibration(xy,"skip"),[18,-1])
        xy.pop("skip")
        self.assertIsNone(side_check.calibration(xy,"a"))

    def test_control_agreement(self):
        for lag in (-25., -15., 0., 5., 14., 23.):
            for k in (-1.,-.5,.3,.9):
                args = lag,np.array([.2,.8,.5]),k
                self.assertEqual(a.classify(*args),side_check.label(*args,(a.BASE,a.DELAY_ZERO)))

    def test_hidden_flip(self):
        p,s = np.array([-5.,5.]),np.array([1.,1.])
        r = side_check.sign_bounds(p,s,np.array([-10.,-10.]),["a","a"])
        self.assertTrue(r["step"]["all_positive_lose"])
        self.assertEqual(r["row"]["fewest"],2)
        self.assertEqual(r["row"]["better_than_both"],1)
        self.assertEqual(r["chunk"]["fewest"],1)
        self.assertEqual(r["row"]["best_gain_by_number_changed"],[-62.5,0.,37.5])

    def test_wrap_disables_bound(self):
        r = side_check.sign_bounds(np.array([-5.]),np.array([1.]),np.array([-170.]),["a"])
        self.assertFalse(r["step"]["no_wrap"])
        self.assertFalse(r["step"]["all_positive_lose"])


class Inventory(unittest.TestCase):
    def setUp(self):
        self.xy = [[-20,0],[-10,0],[0,0],[-10,90],[0,100]]
        self.r = dict(group="demo",receiver="b",source="a",t=60,uncertainty=.5,
                      radius=1.,points=[self.xy]*3,clicks=5,followed=True,
                      **dict.fromkeys(screen.FLAGS, True))

    def test_reject_invalid(self):
        for patch in (dict(outcome=0), dict(t=float("nan")), dict(points=[[1]]),
                      dict(radius=-1), dict(clicks=True), dict(aligned=1)):
            with self.assertRaises(ValueError):
                screen.inventory([self.r | patch])

    def test_missing_or_conflicting(self):
        reflected = (np.array(self.xy)*[1,-1]).tolist()
        for patch, why in [(dict(points=[self.xy]*2+[reflected]), "clock_disagreement"),
                           (dict(uncertainty=.5001),"clock"), (dict(radius=None),"position"),
                           (dict(source="b"),"identity"), (dict(source=None),"identity"),
                           (dict(radius=2.),"ambiguous_separation"),
                           (dict(covered=False),"covered")]:
            x = screen.inventory([self.r | patch])
            self.assertEqual(x["counts"]["dense"], {why:1})

    def test_followup(self):
        rows = [self.r | dict(t=90,clicks=4), self.r | dict(t=89.999),
                self.r | dict(followed=False), self.r | dict(receiver="c",t=65)]
        x = screen.inventory(rows)
        self.assertEqual(x["counts"]["dense"],dict(censored=1,spacing=1,separating_left=1))
        self.assertEqual(x["counts"]["sparse"],dict(separating_left=1))
        self.assertEqual(x["groups_with_both_separating"],1)
        self.assertFalse(x["minimum_counts_only"])
        self.assertEqual(screen.inventory([self.r,self.r | dict(source="c")])
                         ["counts"]["dense"],dict(simultaneous=2))

    def test_support(self):
        right = (np.array(self.xy)*[1,-1]).tolist()
        rows = []
        for i in range(10):
            r = self.r | dict(group=str(i))
            rows.extend([r,r | dict(points=[right]*3,t=90),r | dict(clicks=3,t=120)])
        x = screen.inventory(rows)
        self.assertTrue(x["minimum_counts_only"])
        self.assertEqual(x["dense_separating_right"],10)
        self.assertFalse(screen.inventory(rows[1:])["minimum_counts_only"])


if __name__ == "__main__":
    unittest.main()
