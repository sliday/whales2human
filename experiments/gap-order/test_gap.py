"""Small boundary and scoring checks, no field data needed."""
import unittest
from pathlib import Path
import runpy

globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name('score.py'))).items()
                  if k in ('Mark','Cue','H','US','outcome','eligible','match','flip','Counter','micro')})

def event(i,s,role=1,g=(100000,120000,130000)):
    return Mark(i,'sw106a-test',role,s,s+sum(g),g)


class Checks(unittest.TestCase):
    def setUp(self):
        self.x=event(2,5*US)

    def test_follow_up(self):
        x=self.x
        self.assertEqual(outcome(x,[x]),(0,0,1,0,0,2,2))
        self.assertEqual(outcome(x,[event(3,x.t+H,2)]),(1,0,0,1,0,2,2))
        self.assertEqual(outcome(x,[event(3,x.t+H+1,2)])[2],1)

    def test_competing(self):
        x=self.x
        a,b=event(3,x.t+US),event(4,x.t+US,2)
        self.assertEqual(outcome(x,[a,b])[:2],(.5,.5))
        self.assertEqual(outcome(x,[a,event(5,x.t+US+1,3)]),(0,1,0,1,1,1.000001,1))
        self.assertEqual(outcome(x,[event(1,x.s-H,3)],True)[0],1)

    def test_screen(self):
        first,x,last=event(1,2*US,2),self.x,event(6,self.x.t+H,2)
        def screened(*items):
            return list(eligible([first,*items,last],Counter()))
        self.assertEqual(len(screened(x)),1)
        self.assertFalse(screened(x,event(3,x.t,2)))
        self.assertFalse(screened(x,event(3,x.s,2)))
        self.assertFalse(screened(event(2,x.s,1,(100000,120000,121999))))
        self.assertTrue(screened(event(2,x.s,1,(100000,120000,122000))))

    def test_one_use(self):
        u=Cue(self.x,self.x.gaps,(0,0))
        v=Cue(event(3,6*US,1,(100000,130000,120000)),u.sig,(0,0))
        w=Cue(event(4,8*US,1,(100000,130000,120000)),u.sig,(0,0))
        self.assertEqual(list(match([u,w,v],'strict')),[(u.mark,v.mark)])
        self.assertEqual(list(match([u,w,v],'disjoint')),[(u.mark,w.mark)])
        self.assertFalse(list(match([u,v],'strong')))

    def test_reference(self):
        self.assertEqual(flip([1.,1.,0.]),0.25)
        self.assertEqual(micro('0.0000025'),3)


if __name__=='__main__':
    unittest.main()
