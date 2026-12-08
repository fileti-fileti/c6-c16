"""A, technical test (docs/md-abc.md): group energies must be exact enough to decompose.

Usage: python src/abc/a_check.py <run_dir> <omp_a> <omp_b>
Reads rerun_seg_nt<a>.edr, rerun_two_nt<a>.edr, rerun_two_nt<b>.edr. Pass if, per frame,
(1) sum_s LJ-SR(s, C6) = LJ-SR(C16, C6) and sum_{s<=s'} LJ-SR(s, s') = LJ-SR(C16, C16),
each within 1e-5 |LJ-SR| of that pair, and (2) the total LJ (SR) is the same with omp_a and
omp_b threads and with 2 or 9 groups, within 1e-5 |LJ (SR)|. Coul-SR is printed, not tested
(A uses LJ-SR only).
"""
import os
import sys

import numpy as np
import pyedr

REL_TOL = 1e-5
SEGS = ["s%d" % s for s in range(1, 9)]


def compare(label, a, b, scale):
    diff = np.abs(a - b)
    passed = bool((diff <= REL_TOL * scale).all())
    print("%-34s mean %12.3f; max |diff| = %.4g (tol %.4g) %s"
          % (label, b.mean(), diff.max(), REL_TOL * scale.min(), "PASS" if passed else "FAIL"))
    return passed


def main():
    run, nta, ntb = sys.argv[1], sys.argv[2], sys.argv[3]
    seg = pyedr.edr_to_dict(os.path.join(run, "rerun_seg_nt%s.edr" % nta))
    two = pyedr.edr_to_dict(os.path.join(run, "rerun_two_nt%s.edr" % nta))
    two_b = pyedr.edr_to_dict(os.path.join(run, "rerun_two_nt%s.edr" % ntb))
    assert np.array_equal(seg["Time"], two["Time"]) and np.array_equal(two["Time"], two_b["Time"])
    print("frames (ps):", seg["Time"].tolist())
    ok = True
    for pair, parts in (("C16-C6", ["%s-C6" % s for s in SEGS]),
                        ("C16-C16", ["%s-%s" % (a, b) for i, a in enumerate(SEGS) for b in SEGS[i:]])):
        scale = np.abs(two["LJ-SR:" + pair])
        ok &= compare("LJ-SR %s: sum of 9 groups vs 2" % pair,
                      sum(seg["LJ-SR:" + p] for p in parts), two["LJ-SR:" + pair], scale)
        coul = sum(seg["Coul-SR:" + p] for p in parts) - two["Coul-SR:" + pair]
        print("  (Coul-SR %s, not tested: max |diff| = %.4g)" % (pair, np.abs(coul).max()))
    scale = np.abs(two["LJ (SR)"])
    ok &= compare("LJ (SR) total: %s vs %s threads" % (ntb, nta), two_b["LJ (SR)"], two["LJ (SR)"], scale)
    ok &= compare("LJ (SR) total: 9 vs 2 groups", seg["LJ (SR)"], two["LJ (SR)"], scale)
    print("A technical test:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
