"""Figures and descriptive tables of A, B and C from the registered results
(docs/md-abc.md, "Figures and descriptive tables"; claims B-2, C-2; A-1 descriptive part).

Usage: python src/abc/plot_abc.py <results_dir> <out_dir>   (conda env `analysis`, headnode)
Reads <results_dir>/abc-a/A/<T>_c_XX/a_us_nt16.json, abc-b/B/<T>_c_100/b_p2.json,
abc-c/C/<T>_c_XX/c_dihedrals.json and the registered reports (for the checks).
Writes table_{a,b,c}.csv, fig_{a,b,c}.{svg,pdf,png} and checks.txt in <out_dir>.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from report_a import block_value_sigma  # noqa: E402
from report_a import load as load_a  # noqa: E402
from report_bc import MIXTURES, PURE, TEMPS, value_sigma  # noqa: E402
from report_bc import load as load_bc  # noqa: E402

X_OF = {"c_20": "0.2", "c_40": "0.4", "c_60": "0.6", "c_80": "0.8", "c_100": "1.0"}
# Reference palette of the dataviz method: categorical slots 1-2 (temperatures) and the
# sequential blue ramp, steps 250/400/550/700, for x_C16 = 0.2..0.8; pure C16 in text ink.
T_COLOR = {"298K": "#257de0", "370K": "#f47230"}
X_COLOR = {"c_20": "#84b9f3", "c_40": "#338ced", "c_60": "#1b64be", "c_80": "#0e3d7e",
           "c_100": "#191919"}
X_MARKER = {"c_20": "o", "c_40": "s", "c_60": "^", "c_80": "D", "c_100": "x"}
INK, INK2, GRID = "#191919", "#666666", "#e5e5e5"


def b_curve(data, bin_nm):
    """P2(r) per bin: (r_lo, r_hi, value, sigma, n_pairs); bins empty in any block left out."""
    rows = []
    for k in range(len(data["curve_n"][0])):
        sums = [blk[k] for blk in data["curve_sum"]]
        counts = [blk[k] for blk in data["curve_n"]]
        if min(counts) == 0:
            continue
        v, s = value_sigma(sums, counts)
        rows.append((k * bin_nm, (k + 1) * bin_nm, v, s, sum(counts)))
    return rows


def b_s_from_curve(data, params):
    """S over pairs with r < S_cut from the curve bins, and from the S accumulators."""
    n_cut = int(round(params["S_cut_nm"] / params["bin_nm"]))
    sums = [sum(blk[:n_cut]) for blk in data["curve_sum"]]
    counts = [sum(blk[:n_cut]) for blk in data["curve_n"]]
    assert counts == data["S_n"], (counts, data["S_n"])
    return value_sigma(sums, counts), value_sigma(data["S_sum"], data["S_n"])


def c_profile(data):
    """f_trans(m) per class m = 1..7: list of (value, sigma)."""
    n_cls = len(data["trans"][0])
    return [value_sigma([blk[m] for blk in data["trans"]], [blk[m] for blk in data["total"]])
            for m in range(n_cls)]


def c_overall(data):
    """f_trans over all 13 dihedrals from the class sums."""
    return value_sigma([sum(blk) for blk in data["trans"]], [sum(blk) for blk in data["total"]])


def a_profile(root_a, t, x):
    """Delta u_s = u_s(x) - u_s(1.0), s = 1..8, with sigma_c (16-thread reruns)."""
    def per_s(xx):
        out = load_a(root_a, t, xx, 16)
        return [block_value_sigma(row, out["time_ps"]) for row in out["u_s"]]
    mix, pure = per_s(x), per_s(PURE)
    return [(m[0] - p[0], math.hypot(m[1], p[1])) for m, p in zip(mix, pure)]


def parse_reports(results):
    """Numbers of the registered reports, as printed (strings with 5 decimals)."""
    texts = {}
    for name, rel in (("b", "abc-b/report_bc.txt"), ("c", "abc-c/report_bc.txt"),
                      ("a", "abc-a/report_a.txt")):
        with open(os.path.join(results, rel)) as f:
            texts[name] = f.read()
    a = texts["a"]
    s_b = dict(re.findall(r"^S\((\d+K)\) = (\S+ \+- \S+)", texts["b"], re.M))
    f_c = {(t, x): v for t, x, v in
           re.findall(r"^(\d+K) (c_\d+)\s+f_trans = (\S+ \+- \S+)", texts["c"], re.M)}
    d_a, t = {}, None
    for line in a.splitlines():
        m = re.match(r"^(\d+K)  D\(c_100\)", line)
        if m:
            t = m.group(1)
        m = re.match(r"^  (c_\d+): d = (\S+) ", line)
        if m and t:
            d_a[t, m.group(1)] = m.group(2)
    return s_b, f_c, d_a


def write_csv(path, header, rows, commit):
    with open(path, "w") as f:
        f.write("# commit %s; inputs results/abc-{a,b,c}; docs/md-abc.md, Figures and "
                "descriptive tables\n" % commit)
        f.write(",".join(header) + "\n")
        for r in rows:
            f.write(",".join(r) + "\n")


def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK2)
    ax.tick_params(colors=INK2, labelcolor=INK)
    ax.grid(True, color=GRID, lw=0.5)
    ax.set_axisbelow(True)


def save(fig, out, name):
    """svg is the registered copy (text); pdf and png are for sending."""
    meta = {"pdf": {"CreationDate": None}, "svg": {"Date": None}, "png": None}
    for ext in ("svg", "pdf", "png"):
        fig.savefig(os.path.join(out, "%s.%s" % (name, ext)), dpi=300, bbox_inches="tight",
                    metadata=meta[ext])


def main():
    results, out = sys.argv[1], sys.argv[2]
    commit = common.clean_head()
    os.makedirs(out, exist_ok=True)
    s_b, f_c, d_a = parse_reports(results)
    checks = []

    # B
    curves, rows_b = {}, []
    for t in TEMPS:
        o = load_bc(os.path.join(results, "abc-b", "B", "%s_%s" % (t, PURE), "b_p2.json"))
        curves[t] = b_curve(o["data"], o["params"]["bin_nm"])
        rows_b += [(t, "%.3f" % lo, "%.3f" % hi, "%.6f" % v, "%.6f" % s, "%d" % n)
                   for lo, hi, v, s, n in curves[t]]
        from_curve, from_s = b_s_from_curve(o["data"], o["params"])
        got = "%.5f +- %.5f" % from_curve
        ok = got == s_b[t] and abs(from_curve[0] - from_s[0]) < 1e-9
        checks.append("B %s: S from curve bins %s, report %s -> %s" % (t, got, s_b[t], ok))
    write_csv(os.path.join(out, "table_b.csv"), ["T", "r_lo_nm", "r_hi_nm", "P2", "sigma",
                                                  "n_pairs"], rows_b, commit)

    # C
    prof_c, rows_c = {}, []
    for t in TEMPS:
        for x in MIXTURES + (PURE,):
            o = load_bc(os.path.join(results, "abc-c", "C", "%s_%s" % (t, x), "c_dihedrals.json"))
            prof_c[t, x] = c_profile(o["data"])
            rows_c += [(t, X_OF[x], "%d" % (m + 1), "%.6f" % v, "%.6f" % s)
                       for m, (v, s) in enumerate(prof_c[t, x])]
            got = "%.5f +- %.5f" % c_overall(o["data"])
            checks.append("C %s %s: f_trans from classes %s, report %s -> %s"
                          % (t, x, got, f_c[t, x], got == f_c[t, x]))
    write_csv(os.path.join(out, "table_c.csv"), ["T", "x_C16", "m", "f_trans", "sigma"],
              rows_c, commit)

    # A
    prof_a, rows_a = {}, []
    root_a = os.path.join(results, "abc-a", "A")
    for t in TEMPS:
        for x in MIXTURES:
            prof_a[t, x] = a_profile(root_a, t, x)
            rows_a += [(t, X_OF[x], "%d" % (s + 1), "%.6f" % v, "%.6f" % sc)
                       for s, (v, sc) in enumerate(prof_a[t, x])]
            got = "%.5f" % (prof_a[t, x][0][0] - prof_a[t, x][7][0])
            checks.append("A %s %s: du_1 - du_8 %s, report d %s -> %s"
                          % (t, x, got, d_a[t, x], got == d_a[t, x]))
    write_csv(os.path.join(out, "table_a.csv"), ["T", "x_C16", "s", "du_kJ_per_mol", "sigma_c"],
              rows_a, commit)

    with open(os.path.join(out, "checks.txt"), "w") as f:
        f.write("commit %s\n" % commit + "\n".join(checks) + "\n")
    print("\n".join(checks))
    if not all(c.endswith("True") for c in checks):
        sys.exit("a check failed; figures not written")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.labelcolor": INK, "text.color": INK,
                         "svg.hashsalt": "abc", "pdf.compression": 6})
    temp_label = {"298K": "298 K", "370K": "370 K"}

    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.0), sharey=True)
    for ax, t in zip(axes, TEMPS):
        style(ax)
        ax.axhline(0, color=INK2, lw=0.8)
        for x in MIXTURES:
            v = [p[0] for p in prof_a[t, x]]
            e = [p[1] for p in prof_a[t, x]]
            ax.errorbar(range(1, 9), v, yerr=e, color=X_COLOR[x], marker=X_MARKER[x], ms=4,
                        lw=1.5, capsize=0, label=r"$x_{C16}$ = %s" % X_OF[x])
        ax.set_title(temp_label[t], fontsize=9)
        ax.set_xticks(range(1, 9))
        ax.set_xlabel("segment s (1 = CH$_3$ ends, 8 = C8/C9)")
    axes[0].set_ylabel(r"$\Delta u_s$ (kJ mol$^{-1}$ per unit)")
    axes[1].legend(frameon=False, fontsize=8)
    save(fig, out, "fig_a")

    fig, ax = plt.subplots(figsize=(3.6, 3.0))
    style(ax)
    ax.axhline(0, color=INK2, lw=0.8)
    for t in TEMPS:
        r = [(lo + hi) / 2 for lo, hi, _, _, _ in curves[t]]
        v = [c[2] for c in curves[t]]
        s = [c[3] for c in curves[t]]
        ax.fill_between(r, [a - b for a, b in zip(v, s)], [a + b for a, b in zip(v, s)],
                        color=T_COLOR[t], alpha=0.25, lw=0)
        ax.plot(r, v, color=T_COLOR[t], lw=1.5, label=temp_label[t])
    ax.set_xlabel(r"$r_\mathrm{COM}$ (nm)")
    ax.set_ylabel(r"$P_2(r)$, end-to-end vectors")
    ax.legend(frameon=False, fontsize=8)
    save(fig, out, "fig_b")

    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.0), sharey=True)
    for ax, t in zip(axes, TEMPS):
        style(ax)
        for x in (PURE,) + MIXTURES:
            v = [p[0] for p in prof_c[t, x]]
            e = [p[1] for p in prof_c[t, x]]
            ax.errorbar(range(1, 8), v, yerr=e, color=X_COLOR[x], marker=X_MARKER[x], ms=4,
                        lw=1.5, capsize=0, label=r"$x_{C16}$ = %s" % X_OF[x])
        ax.set_title(temp_label[t], fontsize=9)
        ax.set_xticks(range(1, 8))
        ax.set_xlabel("dihedral class m (1 = ends, 7 = centre)")
    axes[0].set_ylabel(r"$f_\mathrm{trans}(m)$")
    axes[1].legend(frameon=False, fontsize=8)
    save(fig, out, "fig_c")
    print("written:", out)


if __name__ == "__main__":
    main()
