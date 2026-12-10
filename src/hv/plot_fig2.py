"""Figure 2 of the manuscript: H^E (a) and V^E (b) against x_C16, MD values of HV-1 with +-sigma
error bars and the experimental points of the coauthors' file. Owner's ok, 2026-12-10: no
PC-SAFT line (source of the v22 curve unconfirmed), delta_P in the caption only.

Usage: python src/hv/plot_fig2.py <results_dir> <exp_csv> <out_dir>   (conda env `analysis`)
Reads <results_dir>/hv/report_hv.txt (HV-1 excess values, as printed) and <exp_csv>
(semicolon-separated; H^E in columns 0-4: source, x1 hexane, T (K), P (kPa), H^E (kJ/mol);
V^E in columns 24-29: source, x1 hexane, x2 hexadecane, T (K), P (kPa), V^E (m3/mol)).
Experimental points are grouped by T rounded to 1 K; x_C16 = 1 - x1.
Writes in <out_dir>: table_fig2.csv (MD numbers only), checks.txt, exp_groups.txt and
fig2.{svg,pdf,png}. Only table_fig2.csv and checks.txt are registered: the figure and
exp_groups.txt carry the coauthors' data and stay out of git (ADR-0101).
"""
import csv
import hashlib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hv_lib as L  # noqa: E402

TEMPS = ("298K", "370K")
MIXTURES = ("c_20", "c_40", "c_60", "c_80")
# Reference palette of the dataviz method (as in src/abc/plot_abc.py): categorical slots 1-2
# for the MD temperatures; experimental points in secondary ink, identity by marker shape.
T_COLOR = {"298K": "#257de0", "370K": "#f47230"}
T_MARKER = {"298K": "o", "370K": "s"}
EXP_MARKER = {293: "v", 298: "o", 303: "D", 313: "s", 349: "^"}
INK, INK2, GRID = "#191919", "#666666", "#e5e5e5"


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def parse_report(path):
    """HV-1 excess values as printed: {(quantity, T, x): (x_str, value, sigma, delta_P)};
    and the molecule counts of the HV-1 table: {(T, x): (N16, N6)}."""
    with open(path) as f:
        text = f.read()
    counts = {(t, x): (int(a), int(b)) for t, x, a, b in
              re.findall(r"^(\d+K)\s+(c_\d+)\s+(\d+)\s+(\d+)\s+\d+\s", text, re.M)}
    sec = text.split("## HV-1 (excess) and HV-2", 1)[1].split("## HV-3", 1)[0]
    out, q = {}, None
    for line in sec.splitlines():
        if line.startswith("H^E (kJ/mol)"):
            q = "HE"
        elif line.startswith("V^E (cm3/mol)"):
            q = "VE"
        m = re.match(r"^  (\d+K) (c_\d+)\s+x_C16 = (\S+): (\S+) \+- (\S+), delta_P = (\S+),",
                     line)
        if m and q:
            out[q, m.group(1), m.group(2)] = m.group(3, 4, 5, 6)
    return out, counts


def parse_exp(path):
    """{("HE"|"VE", T_K): [(x_C16, value, source, T)]}, V^E in cm3/mol; header checks."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f, delimiter=";"))
    head = (rows[1][1] == "X1 Hexane" and rows[1][2] == "T (K)"
            and rows[1][4] == "Excess Enthalpy (kJ/mol)" and rows[3][25] == "X1hexane"
            and rows[3][26] == "X2Hexadecane" and rows[3][27] == "T"
            and rows[3][29] == "VEX(m3/mol)")
    groups, x_ok = {}, True
    for r in rows[2:]:
        if r[0].strip():
            x1, t, h = float(r[1]), float(r[2]), float(r[4])
            x_ok &= 0.0 <= x1 <= 1.0
            groups.setdefault(("HE", int(round(t))), []).append((1.0 - x1, h, r[0].strip(), t))
    for r in rows[4:]:
        if r[24].strip():
            x1, x2, t, v = float(r[25]), float(r[26]), float(r[27]), float(r[29])
            x_ok &= 0.0 <= x1 <= 1.0 and abs(x1 + x2 - 1.0) < 1e-3
            groups.setdefault(("VE", int(round(t))), []).append((1.0 - x1, v * 1e6,
                                                                 r[24].strip(), t))
    return groups, head, x_ok


def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK2)
    ax.tick_params(colors=INK2, labelcolor=INK)
    ax.grid(True, color=GRID, lw=0.5)
    ax.set_axisbelow(True)


def main():
    results, exp_csv, out = sys.argv[1], sys.argv[2], sys.argv[3]
    commit = L.clean_head()
    os.makedirs(out, exist_ok=True)
    report = os.path.join(results, "hv", "report_hv.txt")
    md, counts = parse_report(report)
    groups, head_ok, x_ok = parse_exp(exp_csv)

    checks = ["commit %s" % commit,
              "input %s sha256 %s" % (report, sha256(report)),
              "input %s sha256 %s" % (exp_csv, sha256(exp_csv))]
    checks.append("MD: 16 excess values parsed (H^E, V^E x 2 T x 4 mixtures) -> %s"
                  % (len(md) == 16))
    x_match = all(md[q, t, x][0] == "%.4f" % (counts[t, x][0] / float(sum(counts[t, x])))
                  for (q, t, x) in md)
    checks.append("MD: x_C16 printed = N16/(N16+N6) of the HV-1 table, all 16 -> %s" % x_match)
    x_same = all(md["HE", t, x][0] == md["VE", t, x][0] for t in TEMPS for x in MIXTURES)
    checks.append("MD: same x_C16 for H^E and V^E -> %s" % x_same)
    checks.append("exp: column headers as expected (x1 hexane, T, H^E kJ/mol, V^E m3/mol) -> %s"
                  % head_ok)
    checks.append("exp: 0 <= x1 <= 1, and x1 + x2 = 1 within 1e-3 for V^E -> %s" % x_ok)
    want = {("HE", 298), ("HE", 313), ("HE", 349), ("VE", 293), ("VE", 303), ("VE", 313)}
    checks.append("exp: groups by T are H^E 298/313/349 K and V^E 293/303/313 K (as in v22 "
                  "Figure 2) -> %s" % (set(groups) == want))
    ok = all(c.endswith("True") for c in checks[3:])

    with open(os.path.join(out, "table_fig2.csv"), "w") as f:
        f.write("# commit %s; input results/hv/report_hv.txt (HV-1); MD points of Figure 2; "
                "pure components are 0 by definition\n" % commit)
        f.write("T,x_C16,HE_kJ_per_mol,sigma_HE,deltaP_HE,VE_cm3_per_mol,sigma_VE,deltaP_VE\n")
        for t in TEMPS:
            for x in MIXTURES:
                h, v = md["HE", t, x], md["VE", t, x]
                f.write(",".join((t,) + h + v[1:]) + "\n")
    with open(os.path.join(out, "exp_groups.txt"), "w") as f:
        for key in sorted(groups):
            pts = groups[key]
            f.write("%s %d K: %d points; sources %s; T %s\n"
                    % (key[0], key[1], len(pts), sorted({p[2] for p in pts}),
                       sorted({p[3] for p in pts})))
    if not ok:
        with open(os.path.join(out, "checks.txt"), "w") as f:
            f.write("\n".join(checks) + "\n")
        print("\n".join(checks))
        sys.exit("a check failed; figure not written")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.labelcolor": INK, "text.color": INK,
                         "svg.hashsalt": "fig2", "pdf.compression": 6})

    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.4))
    panels = (("HE", r"$H^\mathrm{E}$ (kJ mol$^{-1}$)", "(a) Excess enthalpy"),
              ("VE", r"$V^\mathrm{E}$ (cm$^3$ mol$^{-1}$)", "(b) Excess volume"))
    for ax, (q, ylabel, title) in zip(axes, panels):
        style(ax)
        ax.axhline(0, color=INK2, lw=0.8)
        for (qq, tk) in sorted(groups):
            if qq != q:
                continue
            pts = sorted(groups[qq, tk])
            ax.plot([p[0] for p in pts], [p[1] for p in pts], ls="none",
                    marker=EXP_MARKER[tk], ms=3.5, mfc="none", mec=INK2, mew=0.8,
                    label="Exp. %d K" % tk)
        for t in TEMPS:
            xs = [0.0] + [float(md[q, t, x][0]) for x in MIXTURES] + [1.0]
            ys = [0.0] + [float(md[q, t, x][1]) for x in MIXTURES] + [0.0]
            es = [0.0] + [float(md[q, t, x][2]) for x in MIXTURES] + [0.0]
            ax.errorbar(xs, ys, yerr=es, color=T_COLOR[t], marker=T_MARKER[t], ms=5, lw=1.5,
                        capsize=2, elinewidth=1.0, zorder=3,
                        label="MD %s K (this work)" % t[:3])
        ax.set_xlim(-0.02, 1.02)
        ax.set_xlabel(r"$x_\mathrm{C16}$")
        ax.set_ylabel(ylabel)
        ax.set_title(title, fontsize=9)
    handles, labels = [], []
    for ax in axes:
        for h, lab in zip(*ax.get_legend_handles_labels()):
            if lab not in labels:
                handles.append(h)
                labels.append(lab)
    order = sorted(range(len(labels)), key=lambda i: (not labels[i].startswith("MD"), labels[i]))
    fig.legend([handles[i] for i in order], [labels[i] for i in order], loc="lower center",
               ncol=7, frameon=False, fontsize=7.5, handletextpad=0.3, columnspacing=1.0)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    meta = {"pdf": {"CreationDate": None}, "svg": {"Date": None}, "png": None}
    for ext in ("svg", "pdf", "png"):
        path = os.path.join(out, "fig2.%s" % ext)
        fig.savefig(path, dpi=300, bbox_inches="tight", metadata=meta[ext])
        checks.append("output fig2.%s sha256 %s" % (ext, sha256(path)))
    with open(os.path.join(out, "checks.txt"), "w") as f:
        f.write("\n".join(checks) + "\n")
    print("\n".join(checks))
    print("written:", out)


if __name__ == "__main__":
    main()
