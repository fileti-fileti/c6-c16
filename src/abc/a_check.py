"""A, technical test (docs/md-abc.md): the 8 segment groups add up to the two-group rerun.

Usage: python src/abc/a_check.py <run_dir>   (reads rerun_seg.edr, rerun_two.edr)
Per frame and for LJ-SR and Coul-SR: sum_s E(s, C6) vs E(C16, C6), and
sum_{s<=s'} E(s, s') vs E(C16, C16). Pass if every |difference| <= 1e-5 |LJ-SR| of that pair.
"""
import os
import sys

import numpy as np
import pyedr

REL_TOL = 1e-5
SEGS = ["s%d" % s for s in range(1, 9)]


def main():
    run = sys.argv[1]
    seg = pyedr.edr_to_dict(os.path.join(run, "rerun_seg.edr"))
    two = pyedr.edr_to_dict(os.path.join(run, "rerun_two.edr"))
    assert np.array_equal(seg["Time"], two["Time"]), "frames differ"
    print("frames (ps):", seg["Time"].tolist())
    ok = True
    for pair, parts in (("C16-C6", ["%s-C6" % s for s in SEGS]),
                        ("C16-C16", ["%s-%s" % (a, b) for i, a in enumerate(SEGS) for b in SEGS[i:]])):
        scale = np.abs(two["LJ-SR:" + pair])
        for term in ("LJ-SR", "Coul-SR"):
            total = sum(seg["%s:%s" % (term, p)] for p in parts)
            diff = np.abs(total - two["%s:%s" % (term, pair)])
            passed = bool((diff <= REL_TOL * scale).all())
            ok &= passed
            print("%-8s %-7s two-group mean %12.3f kJ/mol; max |sum - two| = %.4g (tol %.4g) %s"
                  % (pair, term, two["%s:%s" % (term, pair)].mean(), diff.max(),
                     REL_TOL * scale.min(), "PASS" if passed else "FAIL"))
    print("A technical test:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
