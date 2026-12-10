"""Checks of docs/md-hv.md, run before any value is computed.

Usage: python src/hv/hv_check.py <data_root> <runs_hv_dir>
  <data_root> = ~/aveiro/murilo (read-only, ADR-0008). Creates <runs_hv_dir>/<T>_<x>/ with
  symlinks ener.edr, md.log (the production log), topol.top, grompp.mdp; writes
  <runs_hv_dir>/checks.txt; exits 1 if any check fails. Prints no energy or volume value.
"""
import os
import sys

import numpy as np
import pyedr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hv_lib as L  # noqa: E402

LINKS = ("ener.edr", "md.log", "topol.top", "grompp.mdp")


def link_inputs(data_dir, run_dir, log_name):
    os.makedirs(run_dir, exist_ok=True)
    for name in LINKS:
        src = os.path.join(os.path.abspath(data_dir), log_name if name == "md.log" else name)
        link = os.path.join(run_dir, name)
        if os.path.islink(link):
            if os.readlink(link) != src:
                raise SystemExit("%s points to %s, expected %s" % (link, os.readlink(link), src))
        else:
            os.symlink(src, link)
    return run_dir


def check_system(row, run_dir):
    """Per-system checks; returns (parameters, list of failures, number of edr frames)."""
    fails = []
    t = pyedr.edr_to_dict(os.path.join(run_dir, "ener.edr"))["Time"]
    if len(t) != L.EDR_FRAMES or np.max(np.abs(t - np.arange(L.EDR_FRAMES))) > 1e-6:
        fails.append("edr frames: %d, t %.3f..%.3f ps; expected 0..20000 ps every 1 ps"
                     % (len(t), t[0], t[-1]))
    params = L.parse_mdlog(os.path.join(run_dir, "md.log"))
    params["constraints"] = L.parse_mdp(os.path.join(run_dir, "grompp.mdp"), "constraints")
    mol = L.parse_molecules(os.path.join(run_dir, "topol.top"))
    n16, n6 = mol.get(L.C16, 0), mol.get(L.C6, 0)
    if (n16, n6) != (row["n_c16"], row["n_c6"]) or set(mol) - {L.C16, L.C6}:
        fails.append("molecules %s; expected %s %d, %s %d"
                     % (mol, L.C16, row["n_c16"], L.C6, row["n_c6"]))
    if params["ref-p"] != row["ref_p"]:
        fails.append("ref-p %g bar; expected %g" % (params["ref-p"], row["ref_p"]))
    return params, fails, len(t)


def main(root, runs):
    commit = L.clean_head()
    rows = L.read_systems()
    lines = ["commit %s" % commit, "data_root %s" % os.path.abspath(root)]
    all_fails, by_T = [], {}
    for row in rows:
        name = "%s_%s" % (row["T"], row["x"])
        data_dir = os.path.join(root, row["T"], row["x"], row["job"])
        run_dir = link_inputs(data_dir, os.path.join(runs, name), row["log"])
        params, fails, n = check_system(row, run_dir)
        by_T.setdefault(row["T"], []).append((name, params))
        lines.append("%-10s job %s log %-11s edr frames %d  ref-t %g  ref-p %g  %s"
                     % (name, row["job"], row["log"], n, params["ref-t"], params["ref-p"],
                        "OK" if not fails else "FAIL: " + "; ".join(fails)))
        all_fails += ["%s: %s" % (name, f) for f in fails]
    keys = L.MDLOG_KEYS + ("ref-t", "constraints")
    for T, items in sorted(by_T.items()):
        for key in keys:
            vals = {name: p[key] for name, p in items}
            same = len(set(vals.values())) == 1
            lines.append("%s %-14s %s" % (T, key, "same: %s" % items[0][1][key] if same
                                          else "DIFFER: %s" % vals))
            if not same:
                all_fails.append("%s %s differs: %s" % (T, key, vals))
    lines.append("ALL CHECKS PASSED" if not all_fails else "CHECKS FAILED: %d" % len(all_fails))
    with open(os.path.join(runs, "checks.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 1 if all_fails else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
