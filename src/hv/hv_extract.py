"""Per-system block sums of h, v, rho, <L> and the V/H moments (docs/md-hv.md, Method).

Usage: python src/hv/hv_extract.py <run_dir>
  <run_dir> = runs/hv/<T>_<x>/, prepared by hv_check.py, whose checks.txt (in the parent
  dir) must end with ALL CHECKS PASSED. Writes <run_dir>/hv.json. Prints no value.
"""
import json
import os
import sys

import pyedr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hv_lib as L  # noqa: E402


def main(run_dir):
    commit = L.clean_head()
    with open(os.path.join(os.path.dirname(os.path.abspath(run_dir)), "checks.txt")) as fh:
        checks = fh.read()
    if not checks.rstrip().endswith("ALL CHECKS PASSED"):
        sys.exit("refusing to run: checks.txt does not end with ALL CHECKS PASSED")
    params = L.parse_mdlog(os.path.join(run_dir, "md.log"))
    mol = L.parse_molecules(os.path.join(run_dir, "topol.top"))
    n16, n6 = mol.get(L.C16, 0), mol.get(L.C6, 0)
    e = pyedr.edr_to_dict(os.path.join(run_dir, "ener.edr"))
    data = L.extract_arrays(e["Time"], e["Potential"], e["Volume"], e["Density"], e["Box-X"],
                            n16 + n6, params["ref-p"])
    assert data["frames"] == L.FRAMES_PER_BLOCK, data["frames"]
    inputs = {n: os.path.realpath(os.path.join(run_dir, n)) for n in ("ener.edr", "md.log", "topol.top")}
    out = {"commit": commit, "inputs": inputs,
           "params": {"n_c16": n16, "n_c6": n6, "ref_t": params["ref-t"], "ref_p": params["ref-p"],
                      "window_ps": [L.T_START_PS, L.T_END_PS], "block_ps": L.BLOCK_PS},
           "data": data}
    path = os.path.join(run_dir, "hv.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote %s (frames per block %s)" % (path, data["frames"]))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
