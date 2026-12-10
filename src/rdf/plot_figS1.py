"""SI Figure S1: segment RDFs g(r) between the hexane carbons and the C16 carbons C1, C2, C4,
C6, C8, for x_C16 = 0.2, 0.4 and 0.8 at 298 K and 370 K (x_C16 = 0.6 is Figure 3 of the main
text). docs/md-rdf.md.

Usage: python src/rdf/plot_figS1.py <legacy_rdf_dir> <out_dir>   (conda env `analysis`)
  <legacy_rdf_dir> = results/legacy-rdf. Refuses a dirty work tree; records the commit.
Writes in <out_dir>: checks.txt (commit, sha256 and file checks of every input) and
figS1.{svg,pdf,png}. No number is derived: the curves are drawn as printed in the xvg.
Colour: ordinal blue ramp of the dataviz reference palette (steps 700, 550, 450, 350, 250),
chain end darkest; a dash pattern per carbon as secondary encoding; legend in one panel.
"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rdf_peaks as R  # noqa: E402

FIG_X = (("c_20", "0.2"), ("c_40", "0.4"), ("c_80", "0.8"))
CARBONS = R.TABLE_CARBONS
GROUP = dict(R.GROUPS)
COLOR = {"C1": "#0e3d7e", "C2": "#1b64be", "C4": "#257de0", "C6": "#519ced", "C8": "#84b9f3"}
DASH = {"C1": "-", "C2": (0, (6, 1.5)), "C4": (0, (1.5, 1.2)), "C6": (0, (5, 1.5, 1.5, 1.5)),
        "C8": (0, (3, 2.5))}
INK, INK2, GRID = "#191919", "#666666", "#bdbdbd"


def load(root):
    """(checks, {(T, x, carbon): (r list, g list)}) for the panels of Figure S1."""
    checks, curves = [], {}
    for T, sub, _, b in R.TEMPS:
        for xdir, x in FIG_X:
            for c in CARBONS:
                path = os.path.join(root, T, xdir, sub, "rdf_%s.xvg" % GROUP[c])
                with open(path, "rb") as fh:
                    raw = fh.read()
                command, legend, rows = R.parse_xvg(raw.decode())
                probs = R.check_xvg(command, legend, rows, GROUP[c], b)
                checks.append("%s %s %s sha256 %s: %s" % (T, xdir, os.path.basename(path),
                                                         hashlib.sha256(raw).hexdigest(),
                                                         "; ".join(probs) or "ok"))
                curves[T, x, c] = ([float(r) for r, _ in rows], [float(g) for _, g in rows])
    return checks, curves


def plot(curves, out_dir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.labelcolor": INK, "text.color": INK,
                         "axes.edgecolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                         "xtick.labelcolor": INK, "ytick.labelcolor": INK,
                         "svg.hashsalt": "figS1", "pdf.compression": 6})
    temps = [t for t, _, _, _ in R.TEMPS]
    fig, axes = plt.subplots(len(FIG_X), len(temps), figsize=(7.0, 7.2), sharex=True,
                             sharey=True)
    for i, (_, x) in enumerate(FIG_X):
        for j, T in enumerate(temps):
            ax = axes[i][j]
            ax.axhline(1.0, color=GRID, lw=0.8, zorder=0)
            for c in CARBONS:
                r, g = curves[T, x, c]
                ax.plot(r, g, color=COLOR[c], ls=DASH[c], lw=1.4, label=c)
            ax.set_title(r"$x_{\mathrm{C16}}$ = %s, %s K" % (x, T[:-1]), fontsize=9)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
    axes[0][0].set_xlim(0.25, 1.5)
    axes[0][0].set_ylim(bottom=0.0)
    for ax in axes[-1]:
        ax.set_xlabel("r (nm)")
    for row in axes:
        row[0].set_ylabel("g(r)")
    axes[0][-1].legend(frameon=False, fontsize=8, title="C16 carbon", title_fontsize=8,
                       loc="lower right", handlelength=3.0)
    fig.tight_layout()
    paths = []
    for ext, meta in (("svg", {"Date": None}), ("pdf", {"CreationDate": None}), ("png", {})):
        p = os.path.join(out_dir, "figS1.%s" % ext)
        fig.savefig(p, dpi=300, bbox_inches="tight", metadata=meta)
        paths.append(p)
    plt.close(fig)
    return paths


def main(argv):
    if len(argv) != 3:
        sys.exit(__doc__)
    root, out_dir = argv[1], argv[2]
    commit = R.clean_head()
    checks, curves = load(root)
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    with open(os.path.join(out_dir, "checks.txt"), "w") as fh:
        fh.write("# Figure S1 (docs/md-rdf.md); commit %s; input %s\n"
                 % (commit, os.path.abspath(root)) + "\n".join(checks) + "\n")
    if not all(c.endswith(": ok") for c in checks):
        sys.exit("a file check failed (see checks.txt); figure not written")
    for p in plot(curves, out_dir):
        print(p)


if __name__ == "__main__":
    main(sys.argv)
