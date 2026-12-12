"""Apply the fixed reading rule of B-3 and B-4 (docs/md-b3.md) to the run outputs.

Usage: python src/abc/report_b3.py <runs_b3_dir> <registered_b_dir> <printed_csv>   (env `analysis`)
Reads <runs_b3_dir>/<T>_c_XX/b_p2.json (ten systems), <registered_b_dir>/<T>_c_100/b_p2.json
(B-1, for the rerun check) and the printed values of João's update. Prints S, B-3, B-4 and
the P2(r) table of every system.
"""
import csv
import json
import math
import os
import sys
from decimal import ROUND_HALF_UP, Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_abc import X_OF, b_curve  # noqa: E402
from report_bc import MIXTURES, PURE, TEMPS, combine, load, outcome, value_sigma  # noqa: E402

N_FRAMES = 951
SYSTEMS = MIXTURES + (PURE,)
X_KEY = {v: k for k, v in X_OF.items()}   # "0.2" -> "c_20"


def round_half_up(value, decimals):
    q = Decimal(1).scaleb(-decimals)
    return Decimal(repr(value)).quantize(q, rounding=ROUND_HALF_UP)


def decimals_of(printed):
    return len(printed.split(".")[1]) if "." in printed else 0


def agrees_round(value, printed):
    """Decimals rule: value rounded half up to the printed decimals equals the printed number."""
    return round_half_up(value, decimals_of(printed)) == Decimal(printed)


def significant_digits(printed):
    """Significant digits of a printed integer; trailing zeros are not significant."""
    digits = printed.lstrip("-").rstrip("0")
    return max(len(digits), 1)


def agrees_about(value, printed):
    """'about N': value rounded half up to the significant digits of N equals N."""
    n = Decimal(printed)
    exp = n.adjusted() - significant_digits(printed) + 1
    q = Decimal(1).scaleb(exp)
    return Decimal(repr(value)).quantize(q, rounding=ROUND_HALF_UP) == n


def global_max(curve):
    """(r_centre_nm, value, sigma) of the kept bin with the largest P2."""
    lo, hi, v, s, _n = max(curve, key=lambda row: row[2])
    return round((lo + hi) / 2, 6), v, s


def load_systems(root):
    out = {}
    for t in TEMPS:
        for x in SYSTEMS:
            out[(t, x)] = load(os.path.join(root, "%s_%s" % (t, x), "b_p2.json"))
    return out


def summarise(runs):
    res = {}
    for key, out in runs.items():
        data, params = out["data"], out["params"]
        s, sig = value_sigma(data["S_sum"], data["S_n"])
        curve = b_curve(data, params["bin_nm"])
        res[key] = {"S": s, "sigma_S": sig, "curve": curve, "max": global_max(curve),
                    "pairs": sum(data["S_n"]) / float(N_FRAMES), "commit": out["commit"],
                    "n_C16": params["n_C16"]}
    return res


def b3(res):
    """B-3(a) per mixture and temperature, combined per temperature; B-3(b)."""
    per, comb, d02 = {}, {}, {}
    for t in TEMPS:
        p = res[(t, PURE)]
        for x in MIXTURES:
            m = res[(t, x)]
            d = p["S"] - m["S"]
            sc = math.hypot(p["sigma_S"], m["sigma_S"])
            per[(t, x)] = (d, sc, outcome(d, sc, +1))
        comb[t] = combine([per[(t, x)][2] for x in MIXTURES])
        d02[t] = per[(t, "c_20")]
    big_d = d02["298K"][0] - d02["370K"][0]
    sig_d = math.hypot(d02["298K"][1], d02["370K"][1])
    return per, comb, (big_d, sig_d, outcome(big_d, sig_d, +1))


def recomputed(res, row):
    t, x, q = row["T"], X_KEY[row["x_C16"]], row["quantity"]
    r = res[(t, x)]
    if q in ("S", "sigma_S"):
        return r[q]
    if q == "dS_0.2_minus_1.0":
        return res[(t, "c_20")]["S"] - res[(t, PURE)]["S"]
    if q == "P2max":
        return r["max"][1]
    if q == "sigma_P2max":
        return r["max"][2]
    if q == "r_P2max_nm":
        return r["max"][0]
    if q == "pairs_per_frame_r_lt_1nm":
        return r["pairs"]
    raise ValueError(q)


def b4(res, printed_rows, per, b3b):
    items = []
    for row in printed_rows:
        v = recomputed(res, row)
        if row["rule"] == "round":
            ok = agrees_round(v, row["printed"])
        elif row["rule"] == "about":
            ok = agrees_about(v, row["printed"])
        elif row["rule"] == "bin_centre":
            ok = abs(v - float(row["printed"])) < 1e-9
        else:
            raise ValueError(row["rule"])
        items.append((row["id"], row["printed"], v, ok))
    for t in TEMPS:
        s = [res[(t, x)]["S"] for x in SYSTEMS]
        items.append(("monotonic_%s" % t, "S(0.2)<...<S(1.0)", s, all(a < b for a, b in zip(s, s[1:]))))
    want = {(t, x): ("inconclusive" if (t, x) == ("298K", "c_80") else "yes")
            for t in TEMPS for x in MIXTURES}
    got = {k: per[k][2] for k in want}
    items.append(("2sigma_c_pattern", "yes except 298K x=0.8 inconclusive", got, got == want))
    tail = max(abs(row[2]) for r in res.values() for row in r["curve"] if row[0] >= 1.2 - 1e-9)
    items.append(("tail_beyond_1.2nm", "|P2| < 0.01", tail, tail < 0.01))
    items.append(("larger_at_298K", "B-3(b) yes", b3b[2], b3b[2] == "yes"))
    return items


def rerun_check(runs, registered_root):
    lines = []
    for t in TEMPS:
        reg = load(os.path.join(registered_root, "%s_%s" % (t, PURE), "b_p2.json"))
        same = reg["data"] == runs[(t, PURE)]["data"] and reg["params"] == runs[(t, PURE)]["params"]
        lines.append("rerun check %s pure C16: data equal to registered B-1 -> %s" % (t, same))
    return lines


def main():
    root, reg_root, csv_path = sys.argv[1:4]
    runs = load_systems(root)
    res = summarise(runs)
    with open(csv_path) as f:
        printed = list(csv.DictReader(line for line in f if not line.startswith("#")))
    commits = sorted({r["commit"][:7] for r in res.values()})
    print("# B-3 / B-4 report (docs/md-b3.md); run commits: %s" % ", ".join(commits))
    for line in rerun_check(runs, reg_root):
        print(line)
    print("\n## S = <P2> over C16-C16 pairs with r_COM < 1.0 nm")
    print("T     x_C16  n_C16  S        sigma    pairs/frame  P2max(r_nm, value, sigma)")
    for t in TEMPS:
        for x in SYSTEMS:
            r = res[(t, x)]
            print("%s  %s    %4d   %.5f  %.5f  %8.1f     %.3f  %.6f  %.6f"
                  % (t, X_OF[x], r["n_C16"], r["S"], r["sigma_S"], r["pairs"], r["max"][0],
                     r["max"][1], r["max"][2]))
    per, comb, b3b = b3(res)
    print("\n## B-3(a): d = S(1.0) - S(x), hypothesis d > 0")
    for t in TEMPS:
        for x in MIXTURES:
            d, sc, o = per[(t, x)]
            print("%s x=%s: d = %.5f, 2 sigma_c = %.5f -> %s" % (t, X_OF[x], d, 2 * sc, o))
        print("%s combined -> %s" % (t, comb[t]))
    print("\n## B-3(b): D = d_298K(0.2) - d_370K(0.2) = %.5f, 2 sigma_D = %.5f -> %s"
          % (b3b[0], 2 * b3b[1], b3b[2]))
    print("\n## B-4: printed (João's update) vs recomputed")
    items = b4(res, printed, per, b3b)
    for name, p, v, ok in items:
        vs = ("%.6f" % v) if isinstance(v, float) else str(v)
        print("%-20s printed %-36s recomputed %-40s %s" % (name, p, vs, "agrees" if ok else "DIFFERS"))
    bad = [name for name, _p, _v, ok in items if not ok]
    print("B-4 overall -> %s%s" % ("yes" if not bad else "no", "" if not bad else " (differ: %s)" % ", ".join(bad)))
    print("\n## P2(r), descriptive: r_lo_nm r_hi_nm P2 sigma n_pairs, per system")
    for t in TEMPS:
        for x in SYSTEMS:
            print("# %s x_C16=%s" % (t, X_OF[x]))
            for lo, hi, v, s, n in res[(t, x)]["curve"]:
                print("%.2f %.2f %.6f %.6f %d" % (lo, hi, v, s, n))


if __name__ == "__main__":
    main()
