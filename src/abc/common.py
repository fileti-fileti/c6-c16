"""Shared pieces of A, B, C (docs/md-abc.md, "Common to A, B and C")."""
import json
import os
import subprocess
import sys

import numpy as np

T_START_PS = 1000
T_END_PS = 20000
STRIDE_PS = 20
BLOCK_PS = 3800
N_BLOCKS = 5
C16_RESNAME = "HDX"
C16_NATOMS = 50
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def frame_times_ps():
    """Times of the analysed frames: 1 ns to 20 ns every 20 ps (951 frames)."""
    return list(range(T_START_PS, T_END_PS + 1, STRIDE_PS))


def block_of(t_ps):
    """Block index 0..4 of a frame; the frame at t = 20 ns joins the last block."""
    return min((int(t_ps) - T_START_PS) // BLOCK_PS, N_BLOCKS - 1)


def clean_head():
    """Commit of the repo; exit if the work tree is dirty (runs record the exact commit)."""
    status = subprocess.check_output(["git", "-C", REPO, "status", "--porcelain"])
    if status.strip():
        sys.exit("refusing to run: the work tree of %s is dirty" % REPO)
    return subprocess.check_output(["git", "-C", REPO, "rev-parse", "HEAD"]).decode().strip()


def open_universe(run_dir, data_dir):
    """Open topol.tpr + traj_comp.xtc through symlinks in run_dir, so that the
    MDAnalysis offset cache is written in run_dir and never in the read-only data dir."""
    import MDAnalysis as mda
    os.makedirs(run_dir, exist_ok=True)
    paths = []
    for name in ("topol.tpr", "traj_comp.xtc"):
        link = os.path.join(run_dir, name)
        if not os.path.islink(link):
            os.symlink(os.path.join(os.path.abspath(data_dir), name), link)
        paths.append(link)
    return mda.Universe(*paths)


def c16_molecules(u):
    """C16 atoms as one contiguous AtomGroup of whole residues, 50 atoms each, C1 first."""
    c16 = u.select_atoms("resname %s" % C16_RESNAME)
    n_mol = c16.n_residues
    assert c16.n_atoms == n_mol * C16_NATOMS, "C16 residues do not all have 50 atoms"
    assert (c16.indices == c16.indices[0] + np.arange(c16.n_atoms)).all(), "C16 atoms not contiguous"
    names = c16.names.reshape(n_mol, C16_NATOMS)
    assert (names[:, 0] == "C1").all() and (names[:, 46] == "C16").all(), "C1/C16 not at local 1/47"
    return c16, n_mol


def carbon_local_indices():
    """0-based local indices of C1..C16 in the C16 itp: C1 = 0, C_k = 3k - 2 (k = 2..16)."""
    return [0] + [3 * k - 2 for k in range(2, 17)]


def iterate_frames(u):
    """Yield (block, time_ps) on the analysed frames, checking each frame's time."""
    traj = u.trajectory
    t0, dt = traj[0].time, traj.dt
    for t in frame_times_ps():
        ts = traj[int(round((t - t0) / dt))]
        assert abs(ts.time - t) < 1e-3, "frame time %s != %s" % (ts.time, t)
        yield block_of(t), t


def write_output(path, commit, data_dir, params, data):
    """One JSON per system: provenance, parameters and per-block accumulators."""
    out = {"commit": commit, "data_dir": os.path.abspath(data_dir), "params": params, "data": data}
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
