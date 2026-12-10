"""Shared pieces of the H^E/V^E analysis (docs/md-hv.md, Reading rule)."""
import json
import math
import os
import re
import subprocess
import sys

import numpy as np

T_START_PS = 1000
T_END_PS = 20000
BLOCK_PS = 3800
N_BLOCKS = 5
EDR_FRAMES = 20001                   # 0 to 20 ns every 1 ps
FRAMES_PER_BLOCK = [3800, 3800, 3800, 3800, 3801]
KJMOL_PER_BAR_NM3 = 0.0602214076     # 1 bar nm^3 times N_A, in kJ/mol
CM3MOL_PER_NM3 = 602.214076          # 1 nm^3 per molecule times N_A, in cm^3/mol
R_KJMOL_K = 0.00831446261815324      # k_B N_A, kJ/(mol K)
C16, C6 = "HDX", "HEX"
MDLOG_KEYS = ("dt", "nsteps", "nstenergy", "nstcalcenergy", "coulombtype", "rcoulomb",
              "vdw-type", "vdw-modifier", "rvdw", "DispCorr", "fourierspacing", "pme-order",
              "ewald-rtol")
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))


def read_systems(path=os.path.join(HERE, "systems.txt")):
    """Rows of systems.txt: T, x, job, production log, N_C16, N_C6, expected ref-p (bar)."""
    rows = []
    with open(path) as fh:
        lines = fh.readlines()
    for line in lines:
        f = line.split()
        if line.startswith("#") or len(f) != 7:
            continue
        rows.append({"T": f[0], "x": f[1], "job": f[2], "log": f[3],
                     "n_c16": int(f[4]), "n_c6": int(f[5]), "ref_p": float(f[6])})
    return rows


def clean_head():
    """Commit of the repo; exit if the work tree is dirty (runs record the exact commit)."""
    status = subprocess.check_output(["git", "-C", REPO, "status", "--porcelain"])
    if status.strip():
        sys.exit("refusing to run: the work tree of %s is dirty" % REPO)
    return subprocess.check_output(["git", "-C", REPO, "rev-parse", "HEAD"]).decode().strip()


def parse_mdlog(path):
    """Parameters of MDLOG_KEYS (strings, first occurrence), ref-t and isotropic ref-p (floats)."""
    with open(path, errors="replace") as fh:
        lines = fh.read().splitlines()
    out = {}
    for key in MDLOG_KEYS:
        pat = re.compile(r"^\s+%s\s+=\s+(\S+)\s*$" % re.escape(key))
        vals = [m.group(1) for m in map(pat.match, lines) if m]
        if not vals:
            raise ValueError("%s: %s not found" % (path, key))
        out[key] = vals[0]
    reft = [ln.split(":", 1)[1].split() for ln in lines if re.match(r"^\s+ref-t:", ln)]
    if not reft or len(set(reft[0])) != 1:
        raise ValueError("%s: ref-t missing or not the same for every group" % path)
    out["ref-t"] = float(reft[0][0])
    rows = []
    for ln in lines:
        m = re.match(r"^\s+ref-p\[\s*(\d)\]=\{(.+)\}", ln)
        if m:
            rows.append([float(v) for v in m.group(2).split(",")])
    if len(rows) < 3:
        raise ValueError("%s: ref-p matrix not found" % path)
    p = rows[:3]
    if not (p[0][0] == p[1][1] == p[2][2]) or any(p[i][j] != 0.0 for i in range(3)
                                                  for j in range(3) if i != j):
        raise ValueError("%s: ref-p is not isotropic" % path)
    out["ref-p"] = p[0][0]
    return out


def parse_mdp(path, key):
    """Value of one mdp key (case-insensitive, '_' = '-'), comments stripped; None if absent."""
    with open(path, errors="replace") as fh:
        lines = fh.readlines()
    for line in lines:
        s = line.split(";", 1)[0]
        if "=" in s:
            k, v = s.split("=", 1)
            if k.strip().lower().replace("_", "-") == key:
                return v.strip()
    return None


def parse_molecules(path):
    """Molecule counts of the [ molecules ] section of a topology, summed by name."""
    counts, inside = {}, False
    with open(path, errors="replace") as fh:
        lines = fh.readlines()
    for line in lines:
        s = line.split(";", 1)[0].strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("["):
            inside = s.strip("[] ").lower() == "molecules"
            continue
        if inside:
            name, n = s.split()[:2]
            counts[name] = counts.get(name, 0) + int(n)
    return counts


def in_window(t):
    """Frames with t from 1 ns to 20 ns."""
    return (t >= T_START_PS - 1e-6) & (t <= T_END_PS + 1e-6)


def block_index(t):
    """Block 0..4 of each frame; the frame at t = 20 ns joins the last block."""
    return np.minimum((np.rint(t).astype(int) - T_START_PS) // BLOCK_PS, N_BLOCKS - 1)


def extract_arrays(t, U, V, rho, L, n_mol, p_ref):
    """Per-block sums and counts of h, v, rho, L and the V/H moments, over the window.
    h = (U + p_ref V)/N in kJ/mol, v = V N_A/N in cm^3/mol; H = U + p_ref V per system."""
    w = in_window(t)
    t, U, V, rho, L = (np.asarray(a, dtype=float)[w] for a in (t, U, V, rho, L))
    b = block_index(t)
    H = U + KJMOL_PER_BAR_NM3 * p_ref * V
    series = {"h": H / n_mol, "v": CM3MOL_PER_NM3 * V / n_mol, "rho": rho, "L": L}
    data = {}
    for name, arr in series.items():
        data[name] = {"sums": [float(arr[b == k].sum()) for k in range(N_BLOCKS)],
                      "counts": [int((b == k).sum()) for k in range(N_BLOCKS)]}
    data["frames"] = data["h"]["counts"]
    data["fluct"] = {"V_mean": float(V.mean()), "V_var": float(V.var(ddof=1)),
                     "VH_cov": float(np.cov(V, H, ddof=1)[0, 1])}
    return data


def value_sigma(sums, counts):
    """Value = mean over all frames; sigma = sample std (n - 1) of the block means / sqrt(n)."""
    means = [s / n for s, n in zip(sums, counts)]
    k = len(means)
    mm = sum(means) / k
    sd = math.sqrt(sum((m - mm) ** 2 for m in means) / (k - 1))
    return sum(sums) / sum(counts), sd / math.sqrt(k)


def kappa_T(v_var, v_mean, T):
    """Isothermal compressibility (1/bar) from NPT volume fluctuations (V in nm^3)."""
    return v_var * KJMOL_PER_BAR_NM3 / (R_KJMOL_K * T * v_mean)


def alpha_P(vh_cov, v_mean, T):
    """Thermal expansivity (1/K) from cov(V, H), V in nm^3, H in kJ/mol."""
    return vh_cov / (R_KJMOL_K * T * T * v_mean)


def pressure_shift(v_nm3, kappa, alpha, T, dp_bar):
    """First-order change of v (cm^3/mol) and h (kJ/mol) of a pure liquid under a pressure
    change dp_bar, from the volume per molecule v_nm3: dv = -v kappa dp, dh = v (1 - T alpha) dp."""
    dv = -CM3MOL_PER_NM3 * v_nm3 * kappa * dp_bar
    dh = KJMOL_PER_BAR_NM3 * v_nm3 * (1.0 - T * alpha) * dp_bar
    return dv, dh


def excess(mix, c6, c16, x6, x16):
    """Excess value and sigma from (value, sigma) of the mixture and the two pure liquids."""
    val = mix[0] - x6 * c6[0] - x16 * c16[0]
    sig = math.sqrt(mix[1] ** 2 + (x6 * c6[1]) ** 2 + (x16 * c16[1]) ** 2)
    return val, sig


def sign_outcome(value, margin):
    """HV-2: positive if value > margin, negative if value < -margin, else indistinguishable."""
    if value > margin:
        return "positive"
    if value < -margin:
        return "negative"
    return "indistinguishable from zero"


def agree_outcome(d, margin):
    """HV-3: agrees if |d| <= margin, differs otherwise."""
    return "agrees" if abs(d) <= margin else "differs"


def load_json(path):
    with open(path) as f:
        return json.load(f)
