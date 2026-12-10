"""Apply the fixed reading rule of HV-1, HV-2 and HV-3 (docs/md-hv.md) to the run outputs.

Usage: python src/hv/report_hv.py <runs_hv_dir> [<v22_reference.csv>]
  Reads <runs_hv_dir>/<T>_<x>/hv.json. The optional csv (columns T,x,quantity,printed,unit;
  x a mixture or most_negative / least_negative over the four mixtures; quantity HE or VE;
  unit kJ/mol, J/mol or cm3/mol) holds the v22 values for HV-3 (src/hv/v22_reference.csv).
Value = mean over all frames of t = 1-20 ns; sigma = sample std (n - 1) of the 5 block means
/ sqrt(5); excess sigma^2 = s_mix^2 + x_C6^2 s_C6^2 + x_C16^2 s_C16^2; margin m = 2 sigma + delta_P.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hv_lib as L  # noqa: E402

TEMPS = ("298K", "370K")
MIXTURES = ("c_20", "c_40", "c_60", "c_80")
PURE = {"C6": "c_00", "C16": "c_100"}
QUANT = (("h", "H^E", "kJ/mol", "dh"), ("v", "V^E", "cm3/mol", "dv"))


def load_all(root):
    out = {}
    for row in L.read_systems():
        s = L.load_json(os.path.join(root, "%s_%s" % (row["T"], row["x"]), "hv.json"))
        assert s["data"]["frames"] == L.FRAMES_PER_BLOCK, (row, s["data"]["frames"])
        out[row["T"], row["x"]] = s
    return out


def sysval(s, q):
    return L.value_sigma(s["data"][q]["sums"], s["data"][q]["counts"])


def n_mol(s):
    return s["params"]["n_c16"] + s["params"]["n_c6"]


def pure_shift(pure, p_target):
    """First-order shift of a pure reference to the mixtures' ref-p; None if already there."""
    p = pure["params"]
    if p["ref_p"] == p_target:
        return None
    f, T = pure["data"]["fluct"], p["ref_t"]
    kap = L.kappa_T(f["V_var"], f["V_mean"], T)
    alp = L.alpha_P(f["VH_cov"], f["V_mean"], T)
    dv, dh = L.pressure_shift(f["V_mean"] / n_mol(pure), kap, alp, T, p_target - p["ref_p"])
    return {"kappa": kap, "alpha": alp, "dv": dv, "dh": dh, "from": p["ref_p"], "to": p_target}


def excess_table(S):
    """{(T, x, q): (value, sigma, delta_P, margin)} and the pure-reference shifts."""
    res, shifts = {}, {}
    for T in TEMPS:
        p_mix = {S[T, x]["params"]["ref_p"] for x in MIXTURES}
        assert len(p_mix) == 1, (T, p_mix)
        p_target = p_mix.pop()
        shifts[T] = {k: pure_shift(S[T, x], p_target) for k, x in PURE.items()}
        for x in MIXTURES:
            m = S[T, x]
            xw = {"C6": m["params"]["n_c6"] / n_mol(m), "C16": m["params"]["n_c16"] / n_mol(m)}
            for q, _, _, dkey in QUANT:
                val, sig = L.excess(sysval(m, q), sysval(S[T, PURE["C6"]], q),
                                    sysval(S[T, PURE["C16"]], q), xw["C6"], xw["C16"])
                dP = sum(xw[k] * abs(sh[dkey]) for k, sh in shifts[T].items() if sh)
                res[T, x, q] = (val, sig, dP, 2 * sig + dP)
    return res, shifts


def read_reference(path):
    """v22 rows for HV-3: (T, x, q, printed text, value in kJ/mol (HE) or cm3/mol (VE))."""
    conv = {("HE", "kJ/mol"): 1.0, ("HE", "J/mol"): 1e-3, ("VE", "cm3/mol"): 1.0}
    rows = []
    with open(path) as f:
        for r in csv.DictReader(f):
            q = {"HE": "h", "VE": "v"}[r["quantity"]]
            assert r["x"] in MIXTURES + ("most_negative", "least_negative"), r
            rows.append((r["T"], r["x"], q, r["printed"],
                         float(r["printed"]) * conv[r["quantity"], r["unit"]]))
    return rows


def hv3(res, ref_rows):
    """HV-3 per v22 row: (T, x resolved, q, printed, v22, new, d, m, outcome)."""
    out = []
    for T, x, q, printed, v22 in ref_rows:
        if x in ("most_negative", "least_negative"):
            pick = min if x == "most_negative" else max
            x = pick(MIXTURES, key=lambda k: res[T, k, q][0])
        val, _, _, m = res[T, x, q]
        d = val - v22
        out.append((T, x, q, printed, v22, val, d, m, L.agree_outcome(d, m)))
    return out


def main(root, ref_path=None):
    S = load_all(root)
    print("# H^E / V^E report (docs/md-hv.md); commits: %s"
          % ", ".join(sorted({s["commit"][:7] for s in S.values()})))
    print("\n## HV-1. Per system, t = 1-20 ns, value +- sigma (5 blocks)")
    print("%-5s %-5s %5s %5s %5s  %-22s %-22s %-22s %-22s" % (
        "T", "x", "N16", "N6", "p", "rho (kg/m3)", "<L> (nm)", "v (cm3/mol)", "h (kJ/mol)"))
    for row in L.read_systems():
        s = S[row["T"], row["x"]]
        cells = ["%.4f +- %.4f" % sysval(s, "rho"), "%.5f +- %.5f" % sysval(s, "L"),
                 "%.4f +- %.4f" % sysval(s, "v"), "%.5f +- %.5f" % sysval(s, "h")]
        print("%-5s %-5s %5d %5d %5g  %-22s %-22s %-22s %-22s" % (
            row["T"], row["x"], s["params"]["n_c16"], s["params"]["n_c6"],
            s["params"]["ref_p"], *cells))
    res, shifts = excess_table(S)
    print("\n## Pressure shift of pure references to the mixtures' ref-p (delta_P)")
    for T in TEMPS:
        for k, sh in shifts[T].items():
            if sh is None:
                print("%s %s: same ref-p as the mixtures, no shift" % (T, k))
            else:
                print("%s %s: %g -> %g bar, kappa_T = %.4e 1/bar, alpha_P = %.4e 1/K, "
                      "dv = %.5f cm3/mol, dh = %.5f kJ/mol"
                      % (T, k, sh["from"], sh["to"], sh["kappa"], sh["alpha"], sh["dv"], sh["dh"]))
    print("\n## HV-1 (excess) and HV-2 (sign, m = 2 sigma + delta_P)")
    for q, label, unit, _ in QUANT:
        print("%s (%s)" % (label, unit))
        for T in TEMPS:
            for x in MIXTURES:
                val, sig, dP, m = res[T, x, q]
                print("  %s %-5s x_C16 = %.4f: %.5f +- %.5f, delta_P = %.5f, m = %.5f -> %s" % (
                    T, x, S[T, x]["params"]["n_c16"] / n_mol(S[T, x]), val, sig, dP, m,
                    L.sign_outcome(val, m)))
    print("\n## HV-3 (agreement with v22: |new - v22| <= m)")
    if not ref_path:
        print("no v22 reference given: HV-3 not evaluated")
        return
    labels = {q: label for q, label, _, _ in QUANT}
    for T, x, q, printed, v22, val, d, m, oc in hv3(res, read_reference(ref_path)):
        print("  %s %-5s %s: new %.5f, v22 %s (as printed), d = %.5f, m = %.5f -> %s" % (
            T, x, labels[q], val, printed, d, m, oc))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    main(*sys.argv[1:])
