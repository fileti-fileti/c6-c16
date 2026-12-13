"""Technical tests of setup_hv_rep.py on synthetic inputs (no GROMACS, no Packmol).

Run: /usr/bin/python3 -I -m unittest discover -s src/hv_rep -p 'test_*.py'
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import setup_hv_rep as S  # noqa: E402

MDP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mdp")

TOP = """; comment
#include "./oplsaa.ff/forcefield.itp"
#include "HEX_lopls.itp"
#include "HDX_lopls.itp"
[ system ]
C6-C16
[ molecules ]
; name count
HDX               2
HEX               1
"""

ITP = """[ atomtypes ]
 opls_x  C  6  12.011  -0.2  A  0.35  0.27
[ moleculetype ]
; name nrexcl
TWO        3
[ atoms ]
;  nr type resnr res atom cgnr charge mass
    1  opls_x  1  TWO  C1   1  -0.1  12.011
    2  opls_x  1  TWO  H9   1   0.1   1.008
[ bonds ]
    1  2
"""


def pdb(n):
    return "\n".join("HETATM{:5d}  X   UNK     1    {:8.3f}{:8.3f}{:8.3f}  1.00  0.00".format(
        k + 1, 10.0 * k, 1.0, 2.5) for k in range(n)) + "\nEND\n"


class TestHelpers(unittest.TestCase):
    def test_seeds_unique_and_positive(self):
        seeds = {S.seed_of(r, i) for r in S.REPLICAS for i in range(6)}
        self.assertEqual(len(seeds), 18)
        self.assertTrue(all(0 < s < 2 ** 31 for s in seeds))

    def test_topology_parsing(self):
        self.assertEqual(S.top_molecules(TOP), [("HDX", 2), ("HEX", 1)])
        self.assertEqual(S.top_includes(TOP),
                         ["./oplsaa.ff/forcefield.itp", "HEX_lopls.itp", "HDX_lopls.itp"])
        self.assertEqual(S.itp_molecules(ITP), {"TWO": ["C1", "H9"]})

    def test_pack_inp_follows_topology_order(self):
        t = S.pack_inp([("HDX", 2), ("HEX", 1)], 123, box_nm=7.0)
        self.assertIn("seed 123", t)
        self.assertIn("pbc 0. 0. 0. 70.0 70.0 70.0", t)
        self.assertLess(t.index("HDX.pdb"), t.index("HEX.pdb"))
        self.assertIn("number 2", t)

    def test_pdb_to_gro(self):
        mols = [("TWO", 2), ("ONE", 1)]
        names = {"TWO": ["C1", "H9"], "ONE": ["C1"]}
        gro = S.pdb_to_gro(pdb(5), mols, names, 7.0, "t").splitlines()
        self.assertEqual(gro[1].strip(), "5")
        self.assertEqual([l[10:15].strip() for l in gro[2:-1]], ["C1", "H9", "C1", "H9", "C1"])
        self.assertEqual([l[0:5].strip() for l in gro[2:-1]], ["1", "1", "2", "2", "3"])
        self.assertEqual([l[5:10].strip() for l in gro[2:-1]], ["TWO"] * 4 + ["ONE"])
        self.assertAlmostEqual(float(gro[4][20:28]), 2.0)      # 20 A -> 2 nm
        self.assertAlmostEqual(float(gro[2][36:44]), 0.25)
        self.assertEqual([float(v) for v in gro[-1].split()], [7.0] * 3)
        with self.assertRaises(S.SetupError):
            S.pdb_to_gro(pdb(4), mols, names, 7.0, "t")

    def test_mdp_diff(self):
        a = "a = 1 ; x\nb_c = 2\nd = 3\n"
        b = "a = 1\nb-c = 5\ne = 4\n"
        self.assertEqual(S.mdp_diff(a, b), ({"d"}, {"e"}, {"b-c"}))

    def test_eq_and_prod_share_the_physics(self):
        eq = S.read(os.path.join(MDP, "npt_eq.mdp"))
        prod = S.read(os.path.join(MDP, "prod.mdp"))
        only_eq, only_prod, changed = S.mdp_diff(S.render(eq, 7), S.render(prod, 7))
        self.assertEqual(only_eq, {"gen-temp", "gen-seed"})
        self.assertEqual(only_prod, set())
        self.assertEqual(changed, {"nsteps", "nstxout-compressed", "gen-vel", "continuation"})
        p = S.mdp_params(S.render(prod, 7))
        self.assertEqual((p["nsteps"], p["dt"], p["nstenergy"], p["pcoupl"], p["ref-t"]),
                         ("10000000", "0.002", "500", "C-rescale", "298"))
        self.assertEqual(S.mdp_params(S.render(eq, 7))["nsteps"], "5000000")

    def test_render_replaces_every_seed(self):
        for m in S.MDPS:
            t = S.render(S.read(os.path.join(MDP, m + ".mdp")), 31)
            self.assertNotIn("@SEED@", t)

    def test_job_script(self):
        j = S.job_script("298K_c_40_r2", "EPYC_9734", "m1 m2", (8, 7, 7, 0), "12:00:00", "abc")
        self.assertIn("#SBATCH --ntasks=8\n", j)
        self.assertIn("#SBATCH --cpus-per-task=14\n", j)
        self.assertIn("#SBATCH --job-name=hvr-c_40_r2\n", j)
        self.assertIn("module load m1 m2\n", j)
        self.assertIn("bash ./run_one.sh 8 7 7 0\n", j)
        for line in j.splitlines():
            if line.startswith("#SBATCH"):
                self.assertNotIn("#", line[1:])


if __name__ == "__main__":
    unittest.main()
