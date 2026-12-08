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


if __name__ == "__main__":
    unittest.main()
