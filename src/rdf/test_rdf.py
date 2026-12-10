"""Tests of src/rdf/rdf_peaks.py (stdlib only).

Run: python3 -I -m unittest discover -s src/rdf -p 'test_*.py'
"""
import os
import sys
import tempfile
import unittest
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rdf_peaks as R  # noqa: E402

D = Decimal


def xvg_text(group, b, gvals, extra=""):
    lines = ["# Command line:",
             "#   gmx rdf -f c_20/1/traj_comp.xtc -s c_20/1/topol.tpr -n c_20/rdf_segments.ndx "
             "-ref COM_HEX -sel HDX_%s -o rdf_%s.xvg -b %s -rmax 1.5 -bin 0.005 -quiet%s"
             % (group, group, b, extra),
             '@    title "Radial distribution"',
             '@ s0 legend "HDX_%s"' % group]
    lines += ["%.6f %.6f" % (i * 0.005, g) for i, g in enumerate(gvals)]
    return "\n".join(lines) + "\n"


def curve(peak_bin, height, early=None):
    """300 bins: zero core, one peak, then 1.0; optional (bin, height) early maximum."""
    g = [0.0] * 40 + [1.0] * 260
    g[peak_bin] = height
    if early:
        g[early[0]] = early[1]
    return g


def make_tree(root, heights, early=None):
    """heights: {carbon: g_peak}, same for every (T, x). early: (T, x_dir, carbon, bin, g)."""
    for T, sub, ndx, b in R.TEMPS:
        for xdir, _ in R.MIXTURES:
            base = os.path.join(root, T, xdir)
            os.makedirs(os.path.join(base, sub))
            with open(os.path.join(base, ndx), "w") as fh:
                fh.write("[ COM_HEX ]\n1 2 3 4 5 6 7 8 9 10 11 12\n")
                for _, grp in R.GROUPS:
                    fh.write("[ HDX_%s ]\n100 150 200\n" % grp)
            for carbon, grp in R.GROUPS:
                e = None
                if early and early[:3] == (T, xdir, carbon):
                    e = early[3:]
                with open(os.path.join(base, sub, "rdf_%s.xvg" % grp), "w") as fh:
                    fh.write(xvg_text(grp, b, curve(100, heights[carbon], e)))


class TestPeak(unittest.TestCase):
    def test_first_bin_on_ties(self):
        self.assertEqual(R.find_peak([D(0), D("1.3"), D(1), D("1.3"), D(1)]), (1, []))

    def test_early_local_max_above_one(self):
        g = [D(0), D("1.1"), D(1), D("1.5"), D(1)]
        self.assertEqual(R.find_peak(g), (3, [1]))

    def test_early_local_max_below_one_ignored(self):
        g = [D(0), D("0.9"), D("0.8"), D("1.5"), D(1)]
        self.assertEqual(R.find_peak(g), (3, []))

    def test_plateau_counts_as_local_max(self):
        g = [D(0), D("1.1"), D("1.1"), D(1), D("1.5"), D(1)]
        self.assertEqual(R.find_peak(g)[1], [1])

    def test_round_half_up(self):
        self.assertEqual(R.round_half_up("1.245", 2), D("1.25"))
        self.assertEqual(R.round_half_up("1.244999", 2), D("1.24"))
        self.assertEqual(R.round_half_up("0.415000", 3), D("0.415"))


class TestRules(unittest.TestCase):
    def base(self, **kw):
        p = {"C1": D("1.30"), "C2": D("1.40"), "C4": D("1.20"), "C6": D("1.18"),
             "C8": D("1.19"), "C11": D("1.18"), "C13": D("1.20"), "C15": D("1.40")}
        p.update({k: D(v) for k, v in kw.items()})
        return p

    def test_resolved(self):
        gap, dsym, v = R.ordering(self.base())
        self.assertEqual((gap, dsym, v), (D("0.10"), D("0.00"), "resolved"))

    def test_gap_equal_delta_is_not_resolved(self):
        gap, dsym, v = R.ordering(self.base(C15="1.50"))
        self.assertEqual((gap, dsym, v), (D("0.10"), D("0.10"), "not resolved"))

    def test_zero_gap_is_reversed(self):
        self.assertEqual(R.ordering(self.base(C1="1.20"))[2], "reversed")

    def test_missing_peak_undetermined(self):
        p = self.base()
        p["C13"] = None
        p["C4"] = None
        self.assertEqual(R.ordering(p)[2], "undetermined (no peak: C4, C13)")

    def test_agrees_single_and_range(self):
        self.assertEqual(R.agrees("1.249", "1.2", "1.2"), (D("1.2"), True))
        self.assertEqual(R.agrees("1.250", "1.2", "1.2"), (D("1.3"), False))
        self.assertEqual(R.agrees("1.164999", "1.13", "1.16"), (D("1.16"), True))
        self.assertEqual(R.agrees("1.165", "1.13", "1.16"), (D("1.17"), False))


class TestFiles(unittest.TestCase):
    def test_parse_and_check_ok(self):
        cmd, leg, rows = R.parse_xvg(xvg_text("C2", "10000", curve(100, 1.4)))
        self.assertEqual(leg, "HDX_C2")
        self.assertEqual(len(rows), 300)
        self.assertEqual(R.check_xvg(cmd, leg, rows, "C2", "10000"), [])

    def test_check_flags_window_and_selrpos(self):
        cmd, leg, rows = R.parse_xvg(xvg_text("C2", "1000", curve(100, 1.4), " -selrpos mol_com"))
        probs = R.check_xvg(cmd, leg, rows, "C2", "10000")
        self.assertTrue(any(p.startswith("-b is") for p in probs), probs)
        self.assertIn("unexpected option -selrpos", probs)

    def test_check_flags_grid(self):
        cmd, leg, rows = R.parse_xvg(xvg_text("C2", "10000", curve(100, 1.4)[:299]))
        self.assertIn("299 bins, expected 300", R.check_xvg(cmd, leg, rows, "C2", "10000"))

    def test_ndx(self):
        groups = R.read_ndx("[ COM_HEX ]\n1 2 3\n4 5 6\n[ HDX_C1_term ]\n7\n")
        probs, n_c6, n_c16 = R.check_ndx(groups)
        self.assertEqual((n_c6, n_c16), (1, 1))
        self.assertTrue(any(p.startswith("no group HDX_C2") for p in probs))


class TestAnalyse(unittest.TestCase):
    heights = {"C1": 1.3, "C2": 1.4, "C4": 1.2, "C6": 1.2, "C8": 1.2,
               "C11": 1.2, "C13": 1.2, "C15": 1.4}

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_tree(tmp, self.heights)
            checks, peaks = R.analyse(tmp)
        self.assertEqual(len(peaks), 64)
        self.assertTrue(all(c.endswith("ok") for c in checks), checks)
        p = peaks["370K", "0.8", "C8"]
        self.assertEqual((p["g"], p["r"], p["ok"]), ("1.200000", "0.500000", True))
        ref = [{"version": "v22", "T": "298K", "x": "0.6", "carbon": "C2",
                "low": "1.42", "high": "1.42"}]
        text = "\n".join(R.report(peaks, ref))
        self.assertIn("8 of 8 resolved", text)
        self.assertIn("RDF-2 v22: no (0 of 1 agree)", text)

    def test_failed_peak_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_tree(tmp, self.heights, early=("370K", "c_60", "C1", 60, 1.1))
            checks, peaks = R.analyse(tmp)
        self.assertFalse(peaks["370K", "0.6", "C1"]["ok"])
        ref = [{"version": "v22", "T": "370K", "x": "0.6", "carbon": "C1",
                "low": "1.27", "high": "1.27"}]
        text = "\n".join(R.report(peaks, ref))
        self.assertIn("no value for: 370K x=0.6 C1", text)
        self.assertIn("undetermined (no peak: C1)", text)
        self.assertIn("does not hold (7 of 8 resolved)", text)
        self.assertIn("RDF-2 v22: inconclusive", text)

    def test_rdf3_keeps_value_and_lists_early_maximum(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_tree(tmp, self.heights, early=("370K", "c_60", "C1", 60, 1.1))
            checks, peaks = R.analyse(tmp, peak_check=False)
        p = peaks["370K", "0.6", "C1"]
        self.assertEqual((p["g"], p["r"], p["ok"]), ("1.300000", "0.500000", True))
        self.assertTrue(any(c.endswith("(listed only, RDF-3)") for c in checks))
        text = "\n".join(R.report(peaks, None, "RDF-3"))
        self.assertIn("## RDF-3: gap", text)
        self.assertIn("RDF-3, v24 section 4.3 statement", text)
        self.assertIn("holds (8 of 8 resolved)", text)
        self.assertNotIn("RDF-2", text)


if __name__ == "__main__":
    unittest.main()
