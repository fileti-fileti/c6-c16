"""Technical tests of the B-3/B-4 report rules (docs/md-b3.md) on cases with known answers.

Run: /home/eudes/miniforge3/envs/analysis/bin/python -m unittest discover -s src/abc -p 'test_b3.py'
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import report_b3 as R  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


class Rules(unittest.TestCase):
    def test_round_half_up(self):
        self.assertTrue(R.agrees_round(0.10779, "0.1078"))
        self.assertTrue(R.agrees_round(0.00336, "0.0034"))
        self.assertTrue(R.agrees_round(0.08195, "0.0820"))   # half up, trailing zero kept
        self.assertFalse(R.agrees_round(0.08194, "0.0820"))
        self.assertTrue(R.agrees_round(-0.0315, "-0.032"))   # half away from zero
        self.assertTrue(R.agrees_round(0.009553, "0.010"))

    def test_about(self):
        self.assertTrue(R.agrees_about(1641.6, "1600"))      # 2 significant digits
        self.assertFalse(R.agrees_about(1651.0, "1600"))
        self.assertTrue(R.agrees_about(204.0, "200"))        # 1 significant digit
        self.assertFalse(R.agrees_about(251.0, "200"))
        self.assertTrue(R.agrees_about(176.0, "180"))
        self.assertFalse(R.agrees_about(174.9, "180"))

    def test_global_max(self):
        curve = [(0.45, 0.50, 0.20, 0.01, 10), (0.50, 0.55, 0.27, 0.01, 10), (0.55, 0.60, 0.17, 0.01, 10)]
        self.assertEqual(R.global_max(curve), (0.525, 0.27, 0.01))

    def test_b3_and_pattern(self):
        def sysres(s, sig):
            return {"S": s, "sigma_S": sig}
        res = {}
        for t, base in (("298K", 0.108), ("370K", 0.0706)):
            res[(t, "c_100")] = sysres(base, 0.001)
            for x, drop in (("c_80", 0.010), ("c_60", 0.015), ("c_40", 0.020), ("c_20", 0.030)):
                res[(t, x)] = sysres(base - drop, 0.001)
        res[("298K", "c_80")] = sysres(0.1075, 0.003)        # inside 2 sigma_c
        res[("370K", "c_20")] = sysres(0.0706 - 0.011, 0.001)
        per, comb, b3b = R.b3(res)
        self.assertEqual(per[("298K", "c_80")][2], "inconclusive")
        self.assertEqual(comb, {"298K": "inconclusive", "370K": "yes"})
        self.assertEqual(b3b[2], "yes")                       # 0.030 - 0.011 >> 2 sigma_D

    def test_printed_csv_parses(self):
        import csv
        with open(os.path.join(HERE, "b4_jc_printed.csv")) as f:
            rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
        self.assertEqual(len(rows), 38)
        self.assertEqual({r["rule"] for r in rows}, {"round", "about", "bin_centre"})
        self.assertTrue(all(r["x_C16"] in R.X_KEY for r in rows))


if __name__ == "__main__":
    unittest.main()
