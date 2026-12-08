"""Technical tests of B and C on synthetic cases with known answers.

Run: /home/eudes/miniforge3/envs/analysis/bin/python -m unittest discover -s src/abc -p 'test_*.py'
"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b_p2  # noqa: E402
import c_dihedrals  # noqa: E402
import common  # noqa: E402

L = 60.0
BOX = np.array([L, L, L, 90.0, 90.0, 90.0])


def quad(phi_deg):
    """Four points whose dihedral is phi_deg."""
    p = np.radians(phi_deg)
    return [np.array([[1.0, 0.0, 0.0]]), np.array([[0.0, 0.0, 0.0]]),
            np.array([[0.0, 0.0, 1.5]]), np.array([[np.cos(p), np.sin(p), 1.5]])]


def zigzag(n=16):
    """Planar all-trans chain."""
    return np.array([[1.27 * k, 0.4 * (k % 2), 0.0] for k in range(n)])


class TestCommon(unittest.TestCase):
    def test_frames_and_blocks(self):
        t = common.frame_times_ps()
        self.assertEqual((len(t), t[0], t[-1]), (951, 1000, 20000))
        counts = np.bincount([common.block_of(x) for x in t])
        self.assertEqual(counts.tolist(), [190, 190, 190, 190, 191])
        self.assertEqual([common.block_of(x) for x in (4780, 4800, 16180, 16200)], [0, 1, 3, 4])

    def test_carbon_indices(self):
        idx = common.carbon_local_indices()
        self.assertEqual((len(idx), idx[:3], idx[-1]), (16, [0, 4, 7], 46))


class TestB(unittest.TestCase):
    def test_end_to_end_across_box(self):
        e = b_p2.end_to_end_units(np.array([[L - 1.0, 5.0, 5.0]]), np.array([[1.0, 5.0, 5.0]]), BOX)
        np.testing.assert_allclose(e, [[1.0, 0.0, 0.0]], atol=1e-6)

    def test_com_of_molecule_split_by_box(self):
        pos = np.array([[[L - 0.5, 3.0, 3.0], [0.5, 3.0, 3.0]]])
        com = b_p2.whole_coms(pos, np.array([[1.0, 1.0]]), BOX)
        self.assertAlmostEqual(com[0, 0] % L, 0.0, places=5)

    def test_p2_bins_and_S(self):
        com = np.array([[0.0, 0.0, 0.0], [5.0, 0.0, 0.0], [0.0, 15.0, 0.0]])
        e = np.array([[1.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
        iu, ju = np.triu_indices(3, k=1)
        d, p2 = b_p2.pair_p2(e, com, BOX, iu, ju)
        np.testing.assert_allclose(p2, [1.0, -0.5, -0.5], atol=1e-12)
        acc = b_p2.new_acc()
        b_p2.accumulate(acc, 2, d, p2)
        self.assertEqual((acc["S_sum"][2], acc["S_n"][2], acc["frames"].tolist()),
                         (1.0, 1, [0, 0, 1, 0, 0]))
        self.assertEqual(np.nonzero(acc["curve_n"][2])[0].tolist(), [10, 30, 31])
        self.assertEqual(acc["curve_sum"][2, [10, 30, 31]].tolist(), [1.0, -0.5, -0.5])


class TestC(unittest.TestCase):
    def test_dihedral_convention(self):
        for phi in (180.0, 60.0, -60.0, 121.0, 119.0):
            got = np.degrees(c_dihedrals.calc_dihedrals(*quad(phi), box=BOX))[0]
            self.assertAlmostEqual(abs(got), abs(phi), places=4)
            self.assertEqual(abs(got) > c_dihedrals.TRANS_MIN_DEG, abs(phi) > 120.0)

    def test_all_trans_chain_across_box(self):
        chain = zigzag() + np.array([L - 9.0, 1.0, 1.0])   # crosses x = L
        wrapped = np.stack([chain, chain % L])
        phi = c_dihedrals.backbone_dihedrals_deg(wrapped, BOX)
        np.testing.assert_allclose(np.abs(phi), 180.0, atol=1e-3)
        acc = c_dihedrals.new_acc()
        c_dihedrals.accumulate(acc, 0, phi)
        self.assertEqual(acc["total"][0].tolist(), [4, 4, 4, 4, 4, 4, 2])
        self.assertEqual(acc["trans"][0].tolist(), acc["total"][0].tolist())


class TestReport(unittest.TestCase):
    def test_value_sigma_uses_n_minus_1(self):
        import report_bc
        # block means 1..5 (counts 1): mean 3, sample sd sqrt(2.5), sigma = sqrt(2.5/5)
        v, s = report_bc.value_sigma([1.0, 2.0, 3.0, 4.0, 5.0], [1, 1, 1, 1, 1])
        self.assertAlmostEqual(v, 3.0)
        self.assertAlmostEqual(s, np.sqrt(0.5))

    def test_outcome_and_combine(self):
        import report_bc
        self.assertEqual([report_bc.outcome(d, 1.0, -1) for d in (-2.1, 2.1, 2.0, -1.0)],
                         ["yes", "no", "inconclusive", "inconclusive"])
        self.assertEqual(report_bc.outcome(2.1, 1.0, +1), "yes")
        self.assertEqual(report_bc.combine(["yes"] * 4), "yes")
        self.assertEqual(report_bc.combine(["yes", "yes", "inconclusive", "no"]), "no")
        self.assertEqual(report_bc.combine(["yes", "yes", "yes", "inconclusive"]), "inconclusive")


if __name__ == "__main__":
    unittest.main()
