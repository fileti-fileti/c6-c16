"""C: trans/gauche populations of the C16 backbone (docs/md-abc.md, C).

Usage: python src/abc/c_dihedrals.py <data_dir> <run_dir>   (conda env `analysis`)
Writes <run_dir>/c_dihedrals.json: per block and class m = 1..7, trans and total counts.
"""
import argparse
import os
import sys

import numpy as np
from MDAnalysis.lib.distances import calc_dihedrals

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

TRANS_MIN_DEG = 120.0                                  # trans if |phi| > 120 deg
CLASS_OF_J = [min(j, 14 - j) for j in range(1, 14)]    # j = 1..13 -> m = 1..7
N_CLASSES = 7


def backbone_dihedrals_deg(cpos, box):
    """Dihedrals C_j-C_j+1-C_j+2-C_j+3, j = 1..13, in degrees, (-180, 180].
    cpos (n_mol, 16, 3); bond vectors at minimum image (molecules may cross the box)."""
    n_mol = cpos.shape[0]
    quads = [cpos[:, i:i + 13].reshape(-1, 3) for i in range(4)]
    return np.degrees(calc_dihedrals(*quads, box=box)).reshape(n_mol, 13)


def new_acc():
    nb = common.N_BLOCKS
    return {"frames": np.zeros(nb, int), "trans": np.zeros((nb, N_CLASSES), int),
            "total": np.zeros((nb, N_CLASSES), int)}


def accumulate(acc, b, phi_deg):
    trans = np.abs(phi_deg) > TRANS_MIN_DEG
    for j, m in enumerate(CLASS_OF_J):
        acc["trans"][b, m - 1] += int(trans[:, j].sum())
        acc["total"][b, m - 1] += trans.shape[0]
    acc["frames"][b] += 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data_dir")
    ap.add_argument("run_dir")
    a = ap.parse_args()
    commit = common.clean_head()
    u = common.open_universe(a.run_dir, a.data_dir)
    c16, n = common.c16_molecules(u)
    local = common.carbon_local_indices()
    names = c16.names.reshape(n, common.C16_NATOMS)[:, local]
    assert (names == ["C%d" % k for k in range(1, 17)]).all(), "carbon indices do not match the itp"
    acc = new_acc()
    for b, _t in common.iterate_frames(u):
        cpos = c16.positions.reshape(n, common.C16_NATOMS, 3)[:, local].astype(float)
        accumulate(acc, b, backbone_dihedrals_deg(cpos, u.dimensions))
    params = {"trans_if_abs_phi_gt_deg": TRANS_MIN_DEG, "class_of_j": CLASS_OF_J, "n_C16": n,
              "frames_ps": [common.T_START_PS, common.T_END_PS, common.STRIDE_PS]}
    common.write_output(os.path.join(a.run_dir, "c_dihedrals.json"), commit, a.data_dir, params,
                        {k: v.tolist() for k, v in acc.items()})


if __name__ == "__main__":
    main()
