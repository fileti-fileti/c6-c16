"""Technical tests of the H^E/V^E code on synthetic cases with known answers.

Run: /home/eudes/miniforge3/envs/analysis/bin/python -m unittest discover -s src/hv -p 'test_*.py'
"""
import math
import os
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hv_lib as L  # noqa: E402
import report_hv as R  # noqa: E402

N_A = 6.02214076e23
K_B = 1.380649e-23

MDLOG = """   dt                             = 0.002
   nsteps                         = 10000000
   nstcalcenergy                  = 100
   nstenergy                      = 500
   coulombtype                    = PME
   rcoulomb-switch                = 0
   rcoulomb                       = 1.7
   vdw-type                       = Cut-off
   vdw-modifier                   = Potential-shift
   rvdw-switch                    = 0
   rvdw                           = 1.7
   DispCorr                       = EnerPres
   fourierspacing                 = 0.12
   pme-order                      = 4
   ewald-rtol                     = 1e-05
   ref-p (3x3):
      ref-p[    0]={ 6.00000e+00,  0.00000e+00,  0.00000e+00}
      ref-p[    1]={ 0.00000e+00,  6.00000e+00,  0.00000e+00}
      ref-p[    2]={ 0.00000e+00,  0.00000e+00,  6.00000e+00}
   ref-t:         370         370
"""

TOP = """#include "oplsaa.ff/forcefield.itp"
[ system ]
mix
[ molecules ]
; Compound        #mols
HDX               266
HEX    398
HEX 2 ; comment
"""


def write_tmp(text):
    f = tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt")
    f.write(text)
    f.close()
    return f.name


def synthetic(n_mol, p_ref, U_of_t, V_of_t):
    t = np.arange(L.EDR_FRAMES, dtype=float)
    U, V = U_of_t(t), V_of_t(t)
    return L.extract_arrays(t, U, V, np.full_like(t, 700.0), np.cbrt(V), n_mol, p_ref)


def as_system(data, n16, n6, p_ref, T):
    return {"data": data, "params": {"n_c16": n16, "n_c6": n6, "ref_p": p_ref, "ref_t": T}}


class TestParsing(unittest.TestCase):
    def test_mdlog(self):
        p = L.parse_mdlog(write_tmp(MDLOG))
        self.assertEqual(p["rcoulomb"], "1.7")
        self.assertEqual(p["rvdw"], "1.7")
        self.assertEqual(p["vdw-type"], "Cut-off")
        self.assertEqual(p["ref-t"], 370.0)
        self.assertEqual(p["ref-p"], 6.0)

    def test_mdlog_anisotropic_refp_refused(self):
        bad = MDLOG.replace("{ 0.00000e+00,  6.00000e+00,", "{ 0.00000e+00,  1.00000e+00,")
        with self.assertRaises(ValueError):
            L.parse_mdlog(write_tmp(bad))

    def test_molecules(self):
        self.assertEqual(L.parse_molecules(write_tmp(TOP)), {"HDX": 266, "HEX": 400})

    def test_mdp(self):
        path = write_tmp("constraints = h-bonds ; LINCS\nnstenergy=500\n")
        self.assertEqual(L.parse_mdp(path, "constraints"), "h-bonds")
        self.assertIsNone(L.parse_mdp(path, "pcoupl"))

    def test_systems_table(self):
        rows = L.read_systems()
        self.assertEqual(len(rows), 12)
        r = [x for x in rows if x["job"] == "3271"][0]
        self.assertEqual(r["log"], "#md.log.1#")
        self.assertEqual([x["ref_p"] for x in rows if x["ref_p"] != 1.0], [6.0])


class TestBlocks(unittest.TestCase):
    def test_window_and_blocks(self):
        d = synthetic(100, 1.0, lambda t: 0 * t, lambda t: 0 * t + 1.0)
        self.assertEqual(d["frames"], L.FRAMES_PER_BLOCK)
        self.assertEqual(sum(d["frames"]), 19001)

    def test_value_sigma(self):
        val, sig = L.value_sigma([1.0, 2.0, 3.0, 4.0, 5.0], [1, 1, 1, 1, 1])
        self.assertAlmostEqual(val, 3.0)
        self.assertAlmostEqual(sig, math.sqrt(2.5 / 5))

    def test_h_and_v(self):
        n, p, U0, V0 = 500, 6.0, -12345.0, 150.0
        d = synthetic(n, p, lambda t: 0 * t + U0, lambda t: 0 * t + V0)
        h, sh = L.value_sigma(d["h"]["sums"], d["h"]["counts"])
        v, sv = L.value_sigma(d["v"]["sums"], d["v"]["counts"])
        h_si = (U0 * 1e3 / N_A + p * 1e5 * V0 * 1e-27) * N_A / n / 1e3   # kJ/mol per molecule
        self.assertAlmostEqual(h, h_si, places=10)
        self.assertAlmostEqual(v, V0 * 1e-21 * N_A / n, places=8)          # cm3/mol
        self.assertLess(max(sh, sv), 1e-12)

    def test_frames_before_1ns_ignored(self):
        d = synthetic(10, 1.0, lambda t: np.where(t < 1000, 1e6, 0.0), lambda t: 0 * t + 1.0)
        self.assertAlmostEqual(L.value_sigma(d["h"]["sums"], d["h"]["counts"])[0],
                               L.KJMOL_PER_BAR_NM3 * 1.0 / 10)


class TestFluctuations(unittest.TestCase):
    def test_kappa_alpha_units_si(self):
        T, Vm, varV, cov = 370.0, 200.0, 0.5, 30.0      # nm^3, nm^6, nm^3 kJ/mol
        kap_si = varV * 1e-54 / (K_B * T * Vm * 1e-27)                  # 1/Pa
        self.assertAlmostEqual(L.kappa_T(varV, Vm, T) / (kap_si * 1e5), 1.0, places=6)
        alp_si = cov * 1e-27 * 1e3 / N_A / (K_B * T * T * Vm * 1e-27)   # 1/K
        self.assertAlmostEqual(L.alpha_P(cov, Vm, T) / alp_si, 1.0, places=6)

    def test_pressure_shift_si(self):
        v, kap, alp, T, dp = 0.25, 3e-4, 2e-3, 370.0, -5.0
        dv, dh = L.pressure_shift(v, kap, alp, T, dp)
        self.assertAlmostEqual(dv, -v * 1e-21 * N_A * kap * dp, places=10)
        dh_si = v * 1e-27 * (1 - T * alp) * dp * 1e5 * N_A / 1e3
        self.assertAlmostEqual(dh / dh_si, 1.0, places=9)
        self.assertGreater(dv, 0.0)          # lower pressure, larger volume

    def test_recover_kappa_from_gaussian_volume(self):
        rng = np.random.default_rng(1)
        T, Vm, kap0 = 370.0, 200.0, 2e-4
        varV = kap0 * L.R_KJMOL_K * T * Vm / L.KJMOL_PER_BAR_NM3
        d = synthetic(1, 1.0, lambda t: 0 * t, lambda t: Vm + math.sqrt(varV) * rng.standard_normal(t.size))
        f = d["fluct"]
        self.assertAlmostEqual(L.kappa_T(f["V_var"], f["V_mean"], T) / kap0, 1.0, delta=0.05)


class TestExcessAndOutcomes(unittest.TestCase):
    def test_ideal_mixture_gives_zero(self):
        val, sig = L.excess((0.4 * 10.0 + 0.6 * 20.0, 0.3), (10.0, 0.1), (20.0, 0.2), 0.4, 0.6)
        self.assertAlmostEqual(val, 0.0)
        self.assertAlmostEqual(sig, math.sqrt(0.09 + 0.0016 + 0.0144))

    def test_outcomes(self):
        self.assertEqual(L.sign_outcome(0.5, 0.4), "positive")
        self.assertEqual(L.sign_outcome(-0.5, 0.4), "negative")
        self.assertEqual(L.sign_outcome(0.4, 0.4), "indistinguishable from zero")
        self.assertEqual(L.agree_outcome(0.4, 0.4), "agrees")
        self.assertEqual(L.agree_outcome(-0.41, 0.4), "differs")

    def test_excess_table_with_pressure_margin(self):
        """Pure C6 at 6 bar, the rest at 1 bar: delta_P = x_C6 |dh| at that T only."""
        rng = np.random.default_rng(2)
        noise = lambda t: rng.standard_normal(t.size)  # noqa: E731
        S = {}
        for T, Tk in (("298K", 298.0), ("370K", 370.0)):
            for x, n16, n6 in (("c_00", 0, 989), ("c_20", 159, 636), ("c_40", 266, 398),
                               ("c_60", 341, 228), ("c_80", 398, 100), ("c_100", 442, 0)):
                p = 6.0 if (T, x) == ("370K", "c_00") else 1.0
                d = synthetic(n16 + n6, p, lambda t: -30.0 * n16 - 10.0 * n6 + 50 * noise(t),
                              lambda t: 0.5 * n16 + 0.2 * n6 + 0.3 * noise(t))
                S[T, x] = as_system(d, n16, n6, p, Tk)
        res, shifts = R.excess_table(S)
        self.assertIsNone(shifts["298K"]["C6"])
        self.assertIsNone(shifts["370K"]["C16"])
        sh = shifts["370K"]["C6"]
        self.assertEqual((sh["from"], sh["to"]), (6.0, 1.0))
        val, sig, dP, m = res["370K", "c_20", "h"]
        self.assertAlmostEqual(dP, 636 / 795 * abs(sh["dh"]))
        self.assertAlmostEqual(m, 2 * sig + dP)
        self.assertEqual(res["298K", "c_40", "v"][2], 0.0)

    def test_hv3_rows_and_extremes(self):
        res = {("298K", x, "v"): (val, 0.01, 0.0, 0.02) for x, val in
               (("c_20", -0.40), ("c_40", -0.50), ("c_60", -0.56), ("c_80", -0.30))}
        res["298K", "c_60", "h"] = (0.100, 0.004, 0.0, 0.008)
        path = write_tmp("T,x,quantity,printed,unit\n298K,c_60,HE,+0.112,kJ/mol\n"
                         "298K,most_negative,VE,-0.57,cm3/mol\n"
                         "298K,least_negative,VE,-0.35,cm3/mol\n"
                         "298K,c_60,HE,112,J/mol\n")
        out = R.hv3(res, R.read_reference(path))
        self.assertEqual([(o[1], o[8]) for o in out], [("c_60", "differs"), ("c_60", "agrees"),
                                                      ("c_80", "differs"), ("c_60", "differs")])
        self.assertAlmostEqual(out[0][6], 0.100 - 0.112)
        self.assertEqual(out[0][3], "+0.112")
        self.assertAlmostEqual(out[3][4], 0.112)

    def test_reference_file_parses(self):
        rows = R.read_reference(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                             "v22_reference.csv"))
        self.assertEqual(len(rows), 8)


if __name__ == "__main__":
    unittest.main()
