"""Technical tests of the descriptive tables of plot_abc.py on synthetic block data.

Run: /home/eudes/miniforge3/envs/analysis/bin/python -m unittest discover -s src/abc -p 'test_*.py'
"""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plot_abc  # noqa: E402


class TestTables(unittest.TestCase):
    def test_b_curve_skips_bins_empty_in_a_block(self):
        data = {"curve_sum": [[0.0, 1.0, 2.0]] * 4 + [[0.0, 1.0, 0.0]],
                "curve_n": [[0, 2, 4]] * 4 + [[1, 2, 0]]}
        rows = plot_abc.b_curve(data, 0.05)
        self.assertEqual(len(rows), 1)
        lo, hi, v, s, n = rows[0]
        self.assertAlmostEqual(lo, 0.05)
        self.assertAlmostEqual(hi, 0.10)
        self.assertAlmostEqual(v, 0.5)
        self.assertAlmostEqual(s, 0.0)
        self.assertEqual(n, 10)

    def test_b_s_from_curve_matches_accumulators(self):
        sums = [[0.0, 0.2, 0.4, 9.0], [0.0, 0.3, 0.1, 9.0], [0.0, 0.1, 0.1, 9.0],
                [0.0, 0.2, 0.2, 9.0], [0.0, 0.5, 0.0, 9.0]]
        counts = [[0, 2, 2, 7]] * 5
        data = {"curve_sum": sums, "curve_n": counts,
                "S_sum": [sum(b[:3]) for b in sums], "S_n": [4] * 5}
        from_curve, from_s = plot_abc.b_s_from_curve(data, {"S_cut_nm": 0.15, "bin_nm": 0.05})
        self.assertAlmostEqual(from_curve[0], from_s[0])
        self.assertAlmostEqual(from_curve[1], from_s[1])

    def test_c_profile_and_overall(self):
        data = {"trans": [[1, 3]] * 4 + [[2, 3]], "total": [[4, 4]] * 5}
        prof = plot_abc.c_profile(data)
        self.assertAlmostEqual(prof[0][0], 6 / 20)
        self.assertAlmostEqual(prof[1][0], 0.75)
        self.assertAlmostEqual(prof[1][1], 0.0)
        means = [0.25] * 4 + [0.5]
        sd = math.sqrt(sum((m - 0.3) ** 2 for m in means) / 4)
        self.assertAlmostEqual(prof[0][1], sd / math.sqrt(5))
        self.assertAlmostEqual(plot_abc.c_overall(data)[0], 21 / 40)


if __name__ == "__main__":
    unittest.main()
