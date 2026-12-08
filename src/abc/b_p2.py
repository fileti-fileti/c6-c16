"""B: orientational correlation of C16 end-to-end vectors, P2(r) and S (docs/md-abc.md, B).

Usage: python src/abc/b_p2.py <data_dir> <run_dir>   (conda env `analysis`)
Writes <run_dir>/b_p2.json with per-block sums and counts (blocks 0..4).
"""
import argparse
import os
import sys

import numpy as np
from MDAnalysis.lib.distances import minimize_vectors, self_distance_array

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

R_MAX_A = 25.0   # curve from 0 to 2.5 nm
BIN_A = 0.5      # bins of 0.05 nm
N_BINS = 50
S_CUT_A = 10.0   # S over pairs with r_COM < 1.0 nm
C16_LOCAL = 46   # 0-based local index of C16 (local atom 47)


def end_to_end_units(c1, c16, box):
    """Unit vectors C1 -> C16; minimum image is exact because |C1C16| < half the box."""
    v = minimize_vectors(c16 - c1, box)
    return v / np.linalg.norm(v, axis=1)[:, None]


def whole_coms(pos, masses, box):
    """Centres of mass of molecules made whole: atoms taken at the minimum image of
    atom 0 of their molecule. pos (n_mol, n_at, 3), masses (n_mol, n_at)."""
    n_mol, n_at, _ = pos.shape
    rel = minimize_vectors((pos - pos[:, :1, :]).reshape(-1, 3), box).reshape(n_mol, n_at, 3)
    assert np.abs(rel).max() < 0.4 * box[:3].min(), "molecule extent too large for this unwrap"
    return pos[:, 0, :] + (rel * masses[..., None]).sum(axis=1) / masses.sum(axis=1)[:, None]


def pair_p2(e, com, box, iu, ju):
    """COM distances and P2 = (3 cos^2 - 1)/2 of all pairs i < j (self_distance_array order)."""
    d = self_distance_array(com, box=box)
    cos = np.einsum("ij,ij->i", e[iu], e[ju])
    return d, 1.5 * cos ** 2 - 0.5


def new_acc():
    nb = common.N_BLOCKS
    return {"frames": np.zeros(nb, int), "S_sum": np.zeros(nb), "S_n": np.zeros(nb, int),
            "curve_sum": np.zeros((nb, N_BINS)), "curve_n": np.zeros((nb, N_BINS), int)}


def accumulate(acc, b, d, p2):
    keep = d < R_MAX_A
    idx = (d[keep] / BIN_A).astype(int)
    acc["curve_sum"][b] += np.bincount(idx, weights=p2[keep], minlength=N_BINS)
    acc["curve_n"][b] += np.bincount(idx, minlength=N_BINS)
    near = d < S_CUT_A
    acc["S_sum"][b] += p2[near].sum()
    acc["S_n"][b] += int(near.sum())
    acc["frames"][b] += 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data_dir")
    ap.add_argument("run_dir")
    a = ap.parse_args()
    commit = common.clean_head()
    u = common.open_universe(a.run_dir, a.data_dir)
    c16, n = common.c16_molecules(u)
    masses = c16.masses.reshape(n, common.C16_NATOMS).astype(float)
    iu, ju = np.triu_indices(n, k=1)
    acc = new_acc()
    for b, _t in common.iterate_frames(u):
        box = u.dimensions
        assert box[:3].min() / 2 > R_MAX_A, "half box below the curve range"
        pos = c16.positions.reshape(n, common.C16_NATOMS, 3).astype(float)
        e = end_to_end_units(pos[:, 0], pos[:, C16_LOCAL], box)
        d, p2 = pair_p2(e, whole_coms(pos, masses, box), box, iu, ju)
        accumulate(acc, b, d, p2)
    params = {"r_max_nm": R_MAX_A / 10, "bin_nm": BIN_A / 10, "S_cut_nm": S_CUT_A / 10,
              "n_C16": n, "frames_ps": [common.T_START_PS, common.T_END_PS, common.STRIDE_PS]}
    common.write_output(os.path.join(a.run_dir, "b_p2.json"), commit, a.data_dir, params,
                        {k: v.tolist() for k, v in acc.items()})


if __name__ == "__main__":
    main()
