import unittest
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from analyze import IMPACT_BANDS, IMPACT_EDGES, citation_boundaries, midpercent, tail, calculate
from compare_figure3a import reconcile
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

    def test_exact_midpoint_uses_lower_band_and_counts_together(self):
        cites = np.array([1] * 4 + [2] * 16)
        limits, cuts, shares = citation_boundaries(cites)
        # Citation count 1 occupies ranks 0--20%; its midpoint is exactly 10%.
        np.testing.assert_array_equal(np.searchsorted(limits, [1, 2]), [0, 2])
        self.assertEqual((cuts[0], shares[0]), (1, .5))

    def test_fig3a_uses_pooled_ranks_and_fractional_rank_overlap(self):
        cites = np.array([1, 1, 2, 2, 2, 2, 2, 2, 2, 3, 4, 6, 7, 9, 10, 10])
        team = np.array([1] * 12 + [12] * 4)
        d = np.linspace(-.9, .8, len(cites))
        rows, _ = calculate(team, cites, d, "test")
        ranked = np.sort(d)
        # Work from individual rank spans in the full dataset, including team 12.
        left = np.array([100 * (cites < x).mean() for x in cites[:12]])
        right = np.array([100 * (cites <= x).mean() for x in cites[:12]])
        for label, lo, hi in zip(IMPACT_BANDS, IMPACT_EDGES, IMPACT_EDGES[1:]):
            midpoint = (left + right) / 2
            whole = (lo < midpoint) & (midpoint <= hi)
            weights = np.maximum(0, np.minimum(right, hi) - np.maximum(left, lo)) / (right-left)
            for panel, membership in [("3a", whole), ("3a-fractional", weights)]:
                output = [r for r in rows if r["panel"] == panel and r["stratum"] == label]
                if not membership.any():
                    self.assertEqual(output, [])
                    continue
                self.assertEqual(len(output), 1)
                self.assertEqual(output[0]["n"], np.count_nonzero(membership))
                expected = np.average(d[:12], weights=membership)
                self.assertAlmostEqual(output[0]["estimate"], midpercent(ranked, expected))

    def test_reconcile_uses_band_and_team_labels(self):
        points = [dict(stratum=label, team_size=size, published=size+band_index)
                  for band_index, label in enumerate(IMPACT_BANDS) for size in range(1, 11)]
        estimates = [dict(**p, panel=panel, source="sample", n=12, estimate=p["published"]+offset)
                     for p in points for panel, offset in [("3a", 1), ("3a-fractional", -2)]]
        rows = list(reconcile(estimates, points[::-1]))
        self.assertEqual(len(rows), 60)
        self.assertTrue(all(r["midrank_minus_published"] == 1 for r in rows))
        self.assertTrue(all(r["fractional_minus_published"] == -2 for r in rows))
        with self.assertRaisesRegex(ValueError, "missing"):
            list(reconcile(estimates, points[:-1]))


if __name__=="__main__":unittest.main()
