"""Apply the fixed reading rule of A (docs/md-abc.md, A, amendments 1-2) to the outputs.

Usage: python src/abc/report_a.py <runs_abc_A_dir>   (reads <T>_c_XX/a_us_nt{8,16}.json)
Per system D = u_1 - u_8 per frame; value = mean over frames; sigma by block averaging
(n - 1). d = D(x) - D(1.0); sigma_c from the 16-thread runs; delta = max |d(16) - d(8)|
over the eight comparisons; yes if d > 2 sigma_c + delta, no if d < -(2 sigma_c + delta).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from report_bc import MIXTURES, PURE, TEMPS, combine, value_sigma  # noqa: E402


def block_value_sigma(values, times):
    """Mean over frames and block-averaging sigma of a per-frame quantity."""
    sums = [0.0] * common.N_BLOCKS
    counts = [0] * common.N_BLOCKS
    for v, t in zip(values, times):
        b = common.block_of(t)
        sums[b] += v
        counts[b] += 1
    assert counts == [190, 190, 190, 190, 191], counts
    return value_sigma(sums, counts)


def outcome_margin(d, sigma_c, delta):
    """Hypothesis d > 0: yes beyond 2 sigma_c + delta, no below -(2 sigma_c + delta)."""
    w = 2 * sigma_c + delta
    if d > w:
        return "yes"
    if d < -w:
        return "no"
    return "inconclusive"


def load(root, t, x, nt):
    with open(os.path.join(root, "%s_%s" % (t, x), "a_us_nt%d.json" % nt)) as f:
        return json.load(f)


def main():
    root = sys.argv[1]
    D, U, commits = {}, {}, set()
    for t in TEMPS:
        for x in MIXTURES + (PURE,):
            for nt in (8, 16):
                out = load(root, t, x, nt)
                commits.add((out["commit"][:7], out["prepare_commit"][:7]))
                u = out["u_s"]
                D[t, x, nt] = block_value_sigma([a - b for a, b in zip(u[0], u[7])], out["time_ps"])
                U[t, x, nt] = [block_value_sigma(row, out["time_ps"]) for row in u]
    d = {(t, x, nt): D[t, x, nt][0] - D[t, PURE, nt][0]
         for t in TEMPS for x in MIXTURES for nt in (8, 16)}
    delta = max(abs(d[t, x, 16] - d[t, x, 8]) for t in TEMPS for x in MIXTURES)
    print("## A. Per-segment intermolecular LJ energy (16-thread reruns; kJ/mol per unit)")
    print("commits (extract, prepare):", sorted(commits))
    print("precision margin delta = max |d(16) - d(8)| = %.5f" % delta)
    for t in TEMPS:
        print("\n%s  D(c_100) = u_1 - u_8 = %.5f +- %.5f" % (t, D[t, PURE, 16][0], D[t, PURE, 16][1]))
        outs = []
        for x in MIXTURES:
            sc = math.hypot(D[t, x, 16][1], D[t, PURE, 16][1])
            outs.append(outcome_margin(d[t, x, 16], sc, delta))
            print("  %s: d = %.5f (8 threads: %.5f), 2 sigma_c + delta = %.5f -> %s"
                  % (x, d[t, x, 16], d[t, x, 8], 2 * sc + delta, outs[-1]))
        print("A-1 at %s: %s" % (t, combine(outs)))
    print("\nDescriptive: Delta u_s = u_s(x) - u_s(1.0) +- sigma_c, s = 1 (CH3 ends) .. 8 (C8, C9)")
    for t in TEMPS:
        print("%s pure u_s: %s" % (t, " ".join("%.4f" % v for v, _ in U[t, PURE, 16])))
        for x in MIXTURES:
            cells = ["%+.4f(%.4f)" % (U[t, x, 16][s][0] - U[t, PURE, 16][s][0],
                                      math.hypot(U[t, x, 16][s][1], U[t, PURE, 16][s][1]))
                     for s in range(8)]
            print("%s %-5s %s" % (t, x, " ".join(cells)))


if __name__ == "__main__":
    main()
