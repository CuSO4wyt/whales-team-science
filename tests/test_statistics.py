import unittest
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from analyze import midpercent, tail, calculate
from prepare import selected


class Estimates(unittest.TestCase):
    def test_shared_distribution_and_tied_tail(self):
        values = np.array([-1., 0., 0., .5, 1., 1.])
        self.assertEqual(midpercent(values, 0.), 100*2/6)
        cut, weight = tail(values)
        self.assertAlmostEqual(((values>cut).sum()+(values==cut).sum()*weight)/len(values), .05)

    def test_median_team_filter_and_zero(self):
        team = np.array([1,1,1,15])
        c = np.array([1,1,10,100])
        rows,info=calculate(team,c,np.array([0.,-.1,.5,1.]),"test")
        median=next(r for r in rows if r["estimate_name"]=="median_citations")
        self.assertEqual((median["n"],median["estimate"],info["n"],info["shown_n"]),(3,1,4,3))

    def test_sample_independent_of_chunk_boundaries(self):
        ix=np.arange(3000,dtype=np.uint64)
        np.testing.assert_array_equal(selected(ix), np.concatenate([selected(x) for x in np.array_split(ix,7)]))


if __name__=="__main__":unittest.main()
