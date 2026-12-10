"""Checks behind the limits of HV-2 and HV-3 (not claims; docs/md-hv.md, Results).

Usage: python src/hv/diag_hv.py <runs_hv_dir>      (reads <runs_hv_dir>/<T>_<x>/hv.json)
Prints, per system, the 5 block means minus the overall value (h in J/mol, v in cm3/mol),
kappa_T and alpha_P from the NPT fluctuations with the barostat of the job, and the
finite-difference alpha = ln(v(370 K)/v(298 K)) / 72 K per composition.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hv_lib as L  # noqa: E402


def barostat(md_log):
    """pcoupl and tau-p from the production md.log."""
    out = {}
    with open(md_log, errors="replace") as fh:
        for line in fh:
            m = re.match(r"^\s+(pcoupl|tau-p)\s+=\s+(\S+)\s*$", line)
            if m and m.group(1) not in out:
                out[m.group(1)] = m.group(2)
    return "%s %s ps" % (out["pcoupl"], out["tau-p"])


def main(root):
    rows = L.read_systems()
    S = {(r["T"], r["x"]): L.load_json(os.path.join(root, "%s_%s" % (r["T"], r["x"]), "hv.json"))
         for r in rows}
    print("# HV checks (docs/md-hv.md); commits: %s"
          % ", ".join(sorted({s["commit"][:7] for s in S.values()})))
    print("\n## Block means minus overall value, blocks 0..4 (h in J/mol, v in cm3/mol)")
    for r in rows:
        d = S[r["T"], r["x"]]["data"]
        cells = []
        for q, fmt, f in (("h", "%+7.1f", 1e3), ("v", "%+7.3f", 1.0)):
            sums, cnt = d[q]["sums"], d[q]["counts"]
            val = sum(sums) / sum(cnt)
            cells.append(" ".join(fmt % ((a / n - val) * f) for a, n in zip(sums, cnt)))
        print("%s %-5s h: %s | v: %s" % (r["T"], r["x"], cells[0], cells[1]))
    print("\n## NPT fluctuations: kappa_T (1/bar), alpha_P (1/K), relative sd of V")
    for r in rows:
        s = S[r["T"], r["x"]]
        f, T = s["data"]["fluct"], s["params"]["ref_t"]
        print("%s %-5s job %s %-26s kappa_T %.3e  alpha_P %.3e  rel. sd(V) %.4f" % (
            r["T"], r["x"], r["job"], barostat(os.path.join(root, "%s_%s" % (r["T"], r["x"]), "md.log")),
            L.kappa_T(f["V_var"], f["V_mean"], T),
            L.alpha_P(f["VH_cov"], f["V_mean"], T), math.sqrt(f["V_var"]) / f["V_mean"]))
    print("\n## Finite-difference alpha = ln(v(370 K)/v(298 K)) / 72 K (1/K)")
    for x in ("c_00", "c_20", "c_40", "c_60", "c_80", "c_100"):
        v = [L.value_sigma(S[T, x]["data"]["v"]["sums"], S[T, x]["data"]["v"]["counts"])[0]
             for T in ("298K", "370K")]
        print("%-5s %.3e" % (x, math.log(v[1] / v[0]) / 72.0))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
