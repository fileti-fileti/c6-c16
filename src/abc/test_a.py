"""Technical tests of A's preparation (pure functions; the rerun itself is a_test.sh).

Run: /home/eudes/miniforge3/envs/analysis/bin/python -m unittest discover -s src/abc -p 'test_*.py'
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a_prepare  # noqa: E402


class TestPrepare(unittest.TestCase):
    def test_units_and_segments(self):
        units = [a_prepare.unit_of_local(i) for i in range(50)]
        self.assertEqual(units[:8], [1, 1, 1, 1, 2, 2, 2, 3])
        self.assertEqual(units[43:], [15, 15, 15, 16, 16, 16, 16])
        self.assertEqual([units.count(k) for k in range(1, 17)], [4] + [3] * 14 + [4])
        segs = [a_prepare.segment_of_unit(k) for k in range(1, 17)]
        self.assertEqual(segs, [1, 2, 3, 4, 5, 6, 7, 8, 8, 7, 6, 5, 4, 3, 2, 1])

    def test_max_bond_distance_linear_and_branched(self):
        self.assertEqual(a_prepare.max_bond_distance(4, [(0, 1), (1, 2), (2, 3)]), 3)
        self.assertEqual(a_prepare.max_bond_distance(4, [(0, 1), (0, 2), (0, 3)]), 2)

    def test_rerun_mdp(self):
        src = "a = 1\nenergygrps = HDX\nnstcalcenergy = 100 ; c\n; energygrps = X\n"
        with tempfile.NamedTemporaryFile("w", suffix=".mdp", delete=False) as f:
            f.write(src)
        out = a_prepare.rerun_mdp(f.name, ["C16", "C6"])
        os.unlink(f.name)
        lines = out.split("\n")
        self.assertEqual(lines[0], "a = 1")
        self.assertTrue(lines[1].startswith("energygrps") and "= C16 C6" in lines[1])
        self.assertTrue(lines[2].startswith("nstcalcenergy") and "= 1 " in lines[2])
        self.assertEqual(lines[3], "; energygrps = X")
        self.assertTrue(any(l.startswith("nstenergy") and "= 1 " in l for l in lines))
        self.assertTrue(any(l.startswith("coulombtype") and "= Cut-off " in l for l in lines))


class TestEnergies(unittest.TestCase):
    def synthetic(self, has_c6):
        import numpy as np
        rng = np.random.default_rng(0)
        groups = ["s%d" % s for s in range(1, 9)] + (["C6"] if has_c6 else [])
        e = {}
        for i, a in enumerate(groups):
            for b in groups[i:]:
                e["LJ-SR:%s-%s" % (a, b)] = rng.uniform(-100, -1, size=3)
        return e, groups

    def test_u_s_sum_identity(self):
        import numpy as np
        import a_extract
        for has_c6 in (True, False):
            e, groups = self.synthetic(has_c6)
            n = 7
            u = a_extract.u_s_frames(e, n, has_c6)
            segs = groups[:8]
            intra = sum(e["LJ-SR:%s-%s" % (a, b)] for i, a in enumerate(segs) for b in segs[i:])
            cross = sum(e["LJ-SR:%s-C6" % s] for s in segs) if has_c6 else 0.0
            # every unit's energy summed over all units: 2 E(C16,C16) + E(C16,C6)
            np.testing.assert_allclose((2 * n * u).sum(axis=0), 2 * intra + cross, rtol=1e-12)
            s3 = (2 * e["LJ-SR:s3-s3"] + sum(e["LJ-SR:%s-s3" % g] for g in ("s1", "s2"))
                  + sum(e["LJ-SR:s3-%s" % g] for g in groups[3:])) / (2 * n)
            np.testing.assert_allclose(u[2], s3, rtol=1e-12)

    def test_outcome_margin_and_blocks(self):
        import common
        import report_a
        self.assertEqual([report_a.outcome_margin(d, 1.0, 0.5) for d in (2.6, 2.4, -2.6)],
                         ["yes", "inconclusive", "no"])
        v, s = report_a.block_value_sigma([3.0] * 951, common.frame_times_ps())
        self.assertEqual((v, s), (3.0, 0.0))


if __name__ == "__main__":
    unittest.main()
