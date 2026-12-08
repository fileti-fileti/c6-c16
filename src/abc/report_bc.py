"""Apply the fixed reading rule of B and C (docs/md-abc.md) to the run outputs.

Usage: python src/abc/report_bc.py <runs_abc_dir>     (reads B/*/b_p2.json, C/*/c_dihedrals.json)
Value = total sum / total count over all frames; sigma = sample std (n - 1) of the 5 block
means / sqrt(5); sigma_c = sqrt(s1^2 + s2^2); outcome yes / no / inconclusive at 2 sigma_c.
"""
import json
import math
import os
import sys

TEMPS = ("298K", "370K")
MIXTURES = ("c_20", "c_40", "c_60", "c_80")
PURE = "c_100"


def value_sigma(sums, counts):
    """Overall value and block-averaging sigma from per-block sums and counts."""
    means = [s / n for s, n in zip(sums, counts)]
    k = len(means)
    mean_of_means = sum(means) / k
    sd = math.sqrt(sum((m - mean_of_means) ** 2 for m in means) / (k - 1))
    return sum(sums) / sum(counts), sd / math.sqrt(k)


def outcome(d, sigma_c, direction):
    """direction +1: hypothesis d > 0; -1: hypothesis d < 0."""
    if direction * d > 2 * sigma_c:
        return "yes"
    if direction * d < -2 * sigma_c:
        return "no"
    return "inconclusive"


def combine(outcomes):
    """Four mixtures at one temperature: yes if all yes, no if any no, else inconclusive."""
    if all(o == "yes" for o in outcomes):
        return "yes"
    if any(o == "no" for o in outcomes):
        return "no"
    return "inconclusive"


def load(path):
    with open(path) as f:
        out = json.load(f)
    assert out["data"]["frames"] == [190, 190, 190, 190, 191], path
    return out


def report_b(root):
    print("## B. Pure C16: S = <P2> over pairs with r_COM < 1.0 nm")
    res = {}
    for t in TEMPS:
        out = load(os.path.join(root, "B", "%s_%s" % (t, PURE), "b_p2.json"))
        res[t] = value_sigma(out["data"]["S_sum"], out["data"]["S_n"])
        print("S(%s) = %.5f +- %.5f   commit %s" % (t, res[t][0], res[t][1], out["commit"][:7]))
    d = res["298K"][0] - res["370K"][0]
    sc = math.hypot(res["298K"][1], res["370K"][1])
    print("B-1: d = S(298K) - S(370K) = %.5f, 2 sigma_c = %.5f -> %s"
          % (d, 2 * sc, outcome(d, sc, +1)))
    print("\nP2(r), descriptive (r = bin centre, nm; pairs over all frames)")
    print("r_nm  " + "  ".join("P2_%s" % t for t in TEMPS))
    curves = {}
    for t in TEMPS:
        data = load(os.path.join(root, "B", "%s_%s" % (t, PURE), "b_p2.json"))["data"]
        s = [sum(col) for col in zip(*data["curve_sum"])]
        n = [sum(col) for col in zip(*data["curve_n"])]
        curves[t] = [si / ni if ni else float("nan") for si, ni in zip(s, n)]
    for i in range(len(curves[TEMPS[0]])):
        print("%.3f  %s" % (0.05 * i + 0.025, "  ".join("%.5f" % curves[t][i] for t in TEMPS)))


def report_c(root):
    print("\n## C. Trans fraction of the C16 backbone (|phi| > 120 deg)")
    for t in TEMPS:
        f = {}
        for x in MIXTURES + (PURE,):
            out = load(os.path.join(root, "C", "%s_%s" % (t, x), "c_dihedrals.json"))
            data = out["data"]
            f[x] = value_sigma([sum(r) for r in data["trans"]], [sum(r) for r in data["total"]])
            by_class = [sum(col_t) / sum(col_n) for col_t, col_n in zip(zip(*data["trans"]), zip(*data["total"]))]
            print("%s %-5s f_trans = %.5f +- %.5f   by class m=1..7: %s   commit %s"
                  % (t, x, f[x][0], f[x][1], " ".join("%.4f" % v for v in by_class), out["commit"][:7]))
        outs = []
        for x in MIXTURES:
            d = f[x][0] - f[PURE][0]
            sc = math.hypot(f[x][1], f[PURE][1])
            outs.append(outcome(d, sc, -1))
            print("  %s: d = f(%s) - f(c_100) = %.5f, 2 sigma_c = %.5f -> %s" % (t, x, d, 2 * sc, outs[-1]))
        print("C-1 at %s: %s" % (t, combine(outs)))


def main():
    root = sys.argv[1]
    report_b(root)
    report_c(root)


if __name__ == "__main__":
    main()
