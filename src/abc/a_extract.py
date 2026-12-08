"""A: per-frame u_s (s = 1..8, kJ/mol per unit) of one system from its rerun edr files.

Usage: python src/abc/a_extract.py <run_dir>   (conda env `analysis`, headnode)
Reads prepare.json and rerun_seg_nt{8,16}.edr; writes a_us_nt{8,16}.json.
u_s = [2 E(s,s) + sum_{X != s} E(s,X)] / (2 N_C16), E = LJ-SR energy-group pair energies.
"""
import json
import os
import sys

import numpy as np
import pyedr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

THREADS = (8, 16)
SEGS = ["s%d" % s for s in range(1, 9)]


def u_s_frames(e, n_c16, has_c6):
    """(8, n_frames) array of u_s from a pyedr dict with LJ-SR:<a>-<b> terms."""
    groups = SEGS + (["C6"] if has_c6 else [])

    def pair(a, b):
        if groups.index(a) > groups.index(b):
            a, b = b, a
        return np.asarray(e["LJ-SR:%s-%s" % (a, b)], dtype=float)

    rows = []
    for g in SEGS:
        total = 2 * pair(g, g) + sum(pair(g, x) for x in groups if x != g)
        rows.append(total / (2 * n_c16))
    return np.array(rows)


def main():
    run = sys.argv[1]
    commit = common.clean_head()
    with open(os.path.join(run, "prepare.json")) as f:
        prep = json.load(f)
    has_c6 = prep["n_C6"] > 0
    for nt in THREADS:
        e = pyedr.edr_to_dict(os.path.join(run, "rerun_seg_nt%d.edr" % nt))
        times = [int(round(t)) for t in e["Time"]]
        assert times == common.frame_times_ps(), "frames differ from the fixed 951"
        u = u_s_frames(e, prep["n_C16"], has_c6)
        out = {"commit": commit, "prepare_commit": prep["commit"], "data_dir": prep["data_dir"],
               "omp_threads": nt, "n_C16": prep["n_C16"], "time_ps": times,
               "u_s": u.tolist()}
        with open(os.path.join(run, "a_us_nt%d.json" % nt), "w") as f:
            json.dump(out, f)
    print(run, "ok")


if __name__ == "__main__":
    main()
