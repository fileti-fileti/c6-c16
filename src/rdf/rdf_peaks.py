#!/usr/bin/env python3
"""First-peak heights of the legacy segment RDFs: Table S7 and the RDF-1/RDF-2 readings.

Usage, from the repo root (stdlib only, Python >= 3.6; refuses a dirty work tree):
  python3 src/rdf/rdf_peaks.py [--rule rdf1|rdf3] <legacy_rdf_dir> <out_dir> [<printed_reference.csv>]
  --rule rdf1 (default): claims RDF-1 and RDF-2, with the peak check below.
  --rule rdf3: claim RDF-3, the same without the peak check (local maxima before the global
  maximum are still listed in checks.txt) and without the RDF-2 section.
  <legacy_rdf_dir> = results/legacy-rdf (ADR-0008). The csv (default
  src/rdf/printed_reference.csv; columns version,T,x,carbon,low,high) holds the peak heights
  printed in v14 and v22, tested by RDF-2.
Writes in <out_dir>: checks.txt, peaks_all.csv (values as printed in the xvg, all eight
groups), table_s7.csv (C1, C2, C4, C6, C8, rounded), report_rdf.txt (also printed).
Rule (docs/md-rdf.md, fixed 2026-12-10): g_peak = largest g over all bins (first bin on ties);
a file with a local maximum (g_i > g_(i-1) and g_i >= g_(i+1)) with g_i > 1 before the peak gets
no value. Rounding half up from the printed value. gap = min(C1, C2) - max(C4, C6, C8);
delta_sym = max |g(C_k) - g(C_(17-k))|, k = 2, 4, 6; resolved if gap > delta_sym, not resolved
if 0 < gap <= delta_sym, reversed if gap <= 0.
"""
import csv
import os
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_REF = os.path.join(REPO, "src", "rdf", "printed_reference.csv")
# T, xvg subdir, ndx name, value of -b (ps) in the gmx rdf command
TEMPS = (("298K", "rdf_segs", "rdf_segments.ndx", "10000"),
         ("370K", "rdf_segs_370K", "rdf_segments_370K.ndx", "1000"))
MIXTURES = (("c_20", "0.2"), ("c_40", "0.4"), ("c_60", "0.6"), ("c_80", "0.8"))
GROUPS = (("C1", "C1_term"), ("C2", "C2"), ("C4", "C4"), ("C6", "C6"),
          ("C8", "C8_center"), ("C11", "C11"), ("C13", "C13"), ("C15", "C15"))
TABLE_CARBONS = ("C1", "C2", "C4", "C6", "C8")
SYM_PAIRS = (("C2", "C15"), ("C4", "C13"), ("C6", "C11"))
N_BINS = 300
BIN = Decimal("0.005")


def clean_head():
    """Commit of the repo; exit if the work tree is dirty (runs record the exact commit)."""
    status = subprocess.check_output(["git", "-C", REPO, "status", "--porcelain"])
    if status.strip():
        sys.exit("refusing to run: the work tree of %s is dirty" % REPO)
    return subprocess.check_output(["git", "-C", REPO, "rev-parse", "HEAD"]).decode().strip()


def parse_xvg(text):
    """(command line, s0 legend, [(r, g) as printed strings]) of a gmx rdf xvg."""
    lines = text.splitlines()
    command = legend = None
    rows = []
    for i, line in enumerate(lines):
        if line.startswith("# Command line:") and i + 1 < len(lines):
            command = lines[i + 1].lstrip("#").strip()
        elif line.startswith("@ s0 legend"):
            legend = line.split("legend", 1)[1].strip().strip('"')
        if not line.strip() or line.startswith(("#", "@")):
            continue
        fields = line.split()
        if len(fields) != 2:
            raise ValueError("expected 2 columns, got %d: %r" % (len(fields), line))
        rows.append((fields[0], fields[1]))
    return command, legend, rows


def options(command):
    """Options of a command line as {flag: value or None}."""
    toks = command.split()
    out = {}
    for i, t in enumerate(toks):
        if t.startswith("-") and len(t) > 1 and not t[1].isdigit():
            nxt = toks[i + 1] if i + 1 < len(toks) else None
            out[t] = nxt if nxt is not None and not nxt.startswith("-") else None
    return out


def check_xvg(command, legend, rows, group, b):
    """List of problems of one xvg against the expected gmx rdf call and grid."""
    probs = []
    if command is None:
        return ["no command line"]
    opt = options(command)
    want = {"-ref": "COM_HEX", "-sel": "HDX_" + group, "-rmax": "1.5", "-bin": "0.005", "-b": b}
    for k, v in sorted(want.items()):
        if opt.get(k) != v:
            probs.append("%s is %r, expected %r" % (k, opt.get(k), v))
    for k in ("-selrpos", "-seltype", "-surf", "-cut", "-excl"):
        if k in opt:
            probs.append("unexpected option %s" % k)
    if legend != "HDX_" + group:
        probs.append("legend %r" % legend)
    if len(rows) != N_BINS:
        probs.append("%d bins, expected %d" % (len(rows), N_BINS))
    for i, (r, _) in enumerate(rows):
        if Decimal(r) != i * BIN:
            probs.append("bin %d at r = %s" % (i, r))
            break
    return probs


def find_peak(g):
    """(index of the first global maximum, indices of local maxima with g > 1 before it)."""
    ip = 0
    for i in range(1, len(g)):
        if g[i] > g[ip]:
            ip = i
    early = [i for i in range(1, ip)
             if g[i] > g[i - 1] and g[i] >= g[i + 1] and g[i] > 1]
    return ip, early


def round_half_up(value, decimals):
    return Decimal(value).quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)


def decimals_of(s):
    return len(s.split(".", 1)[1]) if "." in s else 0


def ordering(peaks):
    """RDF-1 for one (x, T): (gap, delta_sym, verdict); None values if a file has no peak."""
    need = TABLE_CARBONS + tuple(c for p in SYM_PAIRS for c in p if c not in TABLE_CARBONS)
    missing = [c for c in need if peaks.get(c) is None]
    if missing:
        return None, None, "undetermined (no peak: %s)" % ", ".join(missing)
    gap = min(peaks["C1"], peaks["C2"]) - max(peaks["C4"], peaks["C6"], peaks["C8"])
    dsym = max(abs(peaks[a] - peaks[b]) for a, b in SYM_PAIRS)
    if gap <= 0:
        verdict = "reversed"
    elif gap <= dsym:
        verdict = "not resolved"
    else:
        verdict = "resolved"
    return gap, dsym, verdict


def agrees(value, low, high):
    """RDF-2: value rounded half up to the printed decimals equals low..high (inclusive)."""
    dec = max(decimals_of(low), decimals_of(high))
    v = round_half_up(value, dec)
    return v, Decimal(low) <= v <= Decimal(high)


def read_ndx(text):
    groups = {}
    name = None
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("[") and s.endswith("]"):
            name = s[1:-1].strip()
            groups[name] = []
        elif s and name is not None:
            groups[name].extend(int(t) for t in s.split())
    return groups


def check_ndx(groups):
    """(problems, n_c6, n_c16) of one index file."""
    probs = []
    if "COM_HEX" not in groups:
        return ["no COM_HEX group"], None, None
    n_hex = len(groups["COM_HEX"])
    if n_hex % 6:
        probs.append("COM_HEX has %d atoms, not a multiple of 6" % n_hex)
    sizes = {}
    for _, grp in GROUPS:
        key = "HDX_" + grp
        if key not in groups:
            probs.append("no group %s" % key)
        else:
            sizes[key] = len(groups[key])
    if len(set(sizes.values())) > 1:
        probs.append("HDX group sizes differ: %s" % sizes)
    n_c16 = sizes.get("HDX_C1_term")
    return probs, n_hex // 6, n_c16


def analyse(root, peak_check=True):
    """Parse, check and peak-pick every file under root; returns (checks, peaks).
    peak_check False (RDF-3): early local maxima are listed but do not remove the value."""
    checks = []
    peaks = {}  # (T, xlab, carbon) -> dict
    for T, sub, ndx, b in TEMPS:
        for xdir, xlab in MIXTURES:
            base = os.path.join(root, T, xdir)
            with open(os.path.join(base, ndx)) as fh:
                probs, n_c6, n_c16 = check_ndx(read_ndx(fh.read()))
            checks.append("%s %s %s: N_C6 = %s, N_C16 = %s; %s"
                          % (T, xdir, ndx, n_c6, n_c16, "; ".join(probs) or "ok"))
            for carbon, grp in GROUPS:
                path = os.path.join(base, sub, "rdf_%s.xvg" % grp)
                with open(path) as fh:
                    command, legend, rows = parse_xvg(fh.read())
                probs = check_xvg(command, legend, rows, grp, b)
                traj = options(command or "").get("-f")
                g = [Decimal(v) for _, v in rows]
                ip, early = find_peak(g)
                ok = not probs and not (early and peak_check)
                if early:
                    probs.append("local maxima with g > 1 before the global maximum at r = %s%s"
                                 % (", ".join(rows[i][0] for i in early),
                                    "" if peak_check else " (listed only, RDF-3)"))
                checks.append("%s %s %s: -f %s; %s" % (T, xdir, os.path.basename(path), traj,
                                                       "; ".join(probs) or "ok"))
                peaks[T, xlab, carbon] = {"g": rows[ip][1], "r": rows[ip][0], "ok": ok,
                                          "group": grp}
    return checks, peaks


def report(peaks, ref_rows, claim="RDF-1"):
    """Report lines; ref_rows None skips the RDF-2 section."""
    out = []
    w = out.append
    failed = sorted("%s x=%s %s" % k for k, p in peaks.items() if not p["ok"])
    w("## %s: %d of %d files pass; no value for: %s"
      % ("Peak check" if claim == "RDF-1" else "File checks (no peak check under RDF-3)",
         len(peaks) - len(failed), len(peaks), ", ".join(failed) or "none"))
    w("")
    w("## Table S7: first peak g_peak (2 decimals) and r_peak (nm, 3 decimals)")
    w("T     x_C16  " + "  ".join("%-12s" % c for c in TABLE_CARBONS))
    for T, _, _, _ in TEMPS:
        for _, x in MIXTURES:
            cells = []
            for c in TABLE_CARBONS:
                p = peaks[T, x, c]
                cells.append("%-12s" % ("%s @ %s" % (round_half_up(p["g"], 2),
                                                      round_half_up(p["r"], 3))
                                        if p["ok"] else "no value"))
            w("%s  %-5s  %s" % (T, x, "  ".join(cells)))
    w("")
    w("## %s: gap = min(C1, C2) - max(C4, C6, C8); delta_sym = max |C_k - C_(17-k)|, "
      "k = 2, 4, 6 (unrounded)" % claim)
    w("T     x_C16  gap        delta_sym  verdict")
    verdicts = []
    for T, _, _, _ in TEMPS:
        for _, x in MIXTURES:
            vals = {c: (Decimal(peaks[T, x, c]["g"]) if peaks[T, x, c]["ok"] else None)
                    for c, _ in GROUPS}
            gap, dsym, verdict = ordering(vals)
            verdicts.append(verdict)
            w("%s  %-5s  %-9s  %-9s  %s" % (T, x, gap if gap is not None else "-",
                                           dsym if dsym is not None else "-", verdict))
    n_res = sum(v == "resolved" for v in verdicts)
    w(claim + ", v24 section 4.3 statement ('at both temperatures and all compositions'): %s "
      "(%d of %d resolved)" % ("holds" if n_res == len(verdicts) else "does not hold",
                               n_res, len(verdicts)))
    if ref_rows is None:
        return out
    w("")
    w("## RDF-2: printed value vs file value rounded half up to the printed decimals")
    w("version  T     x_C16  carbon  printed      file       rounded  agrees")
    per_version = {}
    for row in ref_rows:
        p = peaks[row["T"], row["x"], row["carbon"]]
        printed = row["low"] if row["low"] == row["high"] else "%s-%s" % (row["low"], row["high"])
        if not p["ok"]:
            per_version.setdefault(row["version"], []).append(None)
            w("%-7s  %s  %-5s  %-6s  %-11s  no value" % (row["version"], row["T"], row["x"],
                                                       row["carbon"], printed))
            continue
        v, ok = agrees(p["g"], row["low"], row["high"])
        per_version.setdefault(row["version"], []).append(ok)
        w("%-7s  %s  %-5s  %-6s  %-11s  %-9s  %-7s  %s" % (row["version"], row["T"], row["x"],
                                                           row["carbon"], printed, p["g"], v,
                                                           "yes" if ok else "no"))
    for version in sorted(per_version):
        res = per_version[version]
        verdict = ("inconclusive" if None in res else "yes" if all(res) else "no")
        w("RDF-2 %s: %s (%d of %d agree)" % (version, verdict, sum(r is True for r in res),
                                             len(res)))
    return out


def read_ref(path):
    with open(path) as fh:
        rows = [r for r in csv.DictReader(l for l in fh if not l.startswith("#"))]
    for r in rows:
        assert set(r) == {"version", "T", "x", "carbon", "low", "high"}, r
        assert Decimal(r["low"]) <= Decimal(r["high"]), r
    return rows


def main(argv):
    args = argv[1:]
    rule = "rdf1"
    if args[:1] == ["--rule"] and len(args) > 1:
        rule, args = args[1], args[2:]
    if rule not in ("rdf1", "rdf3") or len(args) not in (2, 3) or (rule == "rdf3" and len(args) == 3):
        sys.exit(__doc__)
    root, out_dir = args[0], args[1]
    ref = args[2] if len(args) == 3 else DEFAULT_REF
    commit = clean_head()
    checks, peaks = analyse(root, peak_check=(rule == "rdf1"))
    ref_rows = read_ref(ref) if rule == "rdf1" else None
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    if rule == "rdf1":
        head = ("# RDF first peaks (docs/md-rdf.md; claims RDF-1, RDF-2); commit %s; input %s; "
                "reference %s" % (commit, os.path.abspath(root), os.path.relpath(ref, REPO)))
    else:
        head = ("# RDF first peaks, no peak check (docs/md-rdf.md, RDF-3; claim RDF-3); "
                "commit %s; input %s" % (commit, os.path.abspath(root)))
    with open(os.path.join(out_dir, "checks.txt"), "w") as fh:
        fh.write("\n".join([head] + checks) + "\n")
    with open(os.path.join(out_dir, "peaks_all.csv"), "w") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["T", "x_C16", "carbon", "group", "g_peak", "r_peak_nm", "peak_check"])
        for T, _, _, _ in TEMPS:
            for _, x in MIXTURES:
                for c, grp in GROUPS:
                    p = peaks[T, x, c]
                    wr.writerow([T, x, c, grp, p["g"], p["r"], "pass" if p["ok"] else "fail"])
    with open(os.path.join(out_dir, "table_s7.csv"), "w") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["T", "x_C16", "carbon", "g_peak", "r_peak_nm"])
        for T, _, _, _ in TEMPS:
            for _, x in MIXTURES:
                for c in TABLE_CARBONS:
                    p = peaks[T, x, c]
                    wr.writerow([T, x, c] + ([round_half_up(p["g"], 2), round_half_up(p["r"], 3)]
                                             if p["ok"] else ["", ""]))
    text = "\n".join([head, ""] + report(peaks, ref_rows,
                                          "RDF-1" if rule == "rdf1" else "RDF-3")) + "\n"
    with open(os.path.join(out_dir, "report_rdf.txt"), "w") as fh:
        fh.write(text)
    sys.stdout.write(text)


if __name__ == "__main__":
    main(sys.argv)
