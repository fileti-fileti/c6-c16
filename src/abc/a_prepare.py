"""A: prepare an energy-group rerun (docs/md-abc.md, A).

Usage: python src/abc/a_prepare.py <data_dir> <run_dir>   (conda env `analysis`)
Writes in run_dir: index.ndx (System, C16, C6, s1..s8); topol.top and *_lopls.itp copies whose
nrexcl excludes every intramolecular non-bonded pair; a link to the job's oplsaa.ff;
rerun_seg.mdp (energygrps s1..s8 C6) and rerun_two.mdp (C16 C6): the production mdp with
energygrps, nstcalcenergy, nstenergy and coulombtype (Cut-off) changed only; prepare.json.
"""
import json
import os
import re
import shutil
import sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

C6_RESNAME = "HEX"
SEG_GROUPS = ["s%d" % s for s in range(1, 9)] + ["C6"]
TWO_GROUPS = ["C16", "C6"]
INCLUDES = {"./oplsaa.ff/forcefield.itp", "HEX_lopls.itp", "HDX_lopls.itp"}


def unit_of_local(i0):
    """Unit k (1..16) of a C16 atom from its 0-based local index: C1 + H = 0..3,
    C_k + 2 H = 3k-2..3k (k = 2..15), C16 + 3 H = 46..49."""
    if i0 < 4:
        return 1
    if i0 >= 46:
        return 16
    return (i0 + 2) // 3


def segment_of_unit(k):
    return min(k, 17 - k)


def max_bond_distance(n_atoms, bonds):
    """Largest shortest-path length (in bonds) between two atoms of one molecule."""
    nbr = [[] for _ in range(n_atoms)]
    for a, b in bonds:
        nbr[a].append(b)
        nbr[b].append(a)
    worst = 0
    for start in range(n_atoms):
        dist = {start: 0}
        q = deque([start])
        while q:
            a = q.popleft()
            for b in nbr[a]:
                if b not in dist:
                    dist[b] = dist[a] + 1
                    q.append(b)
        assert len(dist) == n_atoms, "molecule is not connected"
        worst = max(worst, max(dist.values()))
    return worst


def local_bonds(residue):
    first = residue.atoms.indices[0]
    return [(b.indices[0] - first, b.indices[1] - first) for b in residue.atoms.bonds]


def check_units(residue):
    """Every hydrogen is in the unit of the carbon it is bonded to; C_k is unit k."""
    names = residue.atoms.names
    for i0, name in enumerate(names):
        if name.startswith("C"):
            assert unit_of_local(i0) == int(name[1:]), (i0, name)
    for a, b in local_bonds(residue):
        if names[a].startswith("H") or names[b].startswith("H"):
            assert unit_of_local(a) == unit_of_local(b), (names[a], names[b])


def write_ndx(path, groups):
    with open(path, "w") as f:
        for name, idx in groups:
            f.write("[ %s ]\n" % name)
            for i in range(0, len(idx), 15):
                f.write(" ".join(str(x + 1) for x in idx[i:i + 15]) + "\n")


def copy_itp_with_nrexcl(src, dst, molname, nrexcl):
    lines = open(src).read().split("\n")
    heads = [i for i, l in enumerate(lines) if re.match(r"\s*\[\s*moleculetype\s*\]", l)]
    assert len(heads) == 1, src
    assert not any(l.strip().startswith("#include") for l in lines), "nested include in " + src
    i = heads[0] + 1
    while lines[i].strip() == "" or lines[i].strip().startswith(";"):
        i += 1
    fields = lines[i].split()
    assert fields[0] == molname and len(fields) == 2, lines[i]
    lines[i] = "%s  %d   ; was %s (c6-c16 analysis A: all intramolecular pairs excluded)" % (
        molname, nrexcl, fields[1])
    with open(dst, "w") as f:
        f.write("\n".join(lines))


def rerun_mdp(src, energygrps):
    """Production mdp with energygrps, nstcalcenergy, nstenergy set; every key once."""
    want = {"energygrps": " ".join(energygrps), "nstcalcenergy": "1", "nstenergy": "1",
            "coulombtype": "Cut-off"}   # PME refuses the exclusions; A uses LJ-SR only
    out, seen = [], set()
    for line in open(src).read().split("\n"):
        key = line.split("=")[0].strip().lower().replace("_", "-") if "=" in line else ""
        if key in want:
            assert key not in seen, "duplicate %s in %s" % (key, src)
            seen.add(key)
            line = "%-24s = %s   ; c6-c16 analysis A rerun" % (key, want[key])
        out.append(line)
    for key in sorted(set(want) - seen):
        out.append("%-24s = %s   ; c6-c16 analysis A rerun" % (key, want[key]))
    return "\n".join(out) + "\n"


def main():
    data_dir, run_dir = sys.argv[1], sys.argv[2]
    commit = common.clean_head()
    u = common.open_universe(run_dir, data_dir)
    c16, n16 = common.c16_molecules(u)
    c6 = u.select_atoms("resname %s" % C6_RESNAME)
    assert c16.n_atoms + c6.n_atoms == u.atoms.n_atoms, "atoms outside HDX and HEX"
    names = c16.names.reshape(n16, common.C16_NATOMS)
    assert (names == names[0]).all(), "C16 molecules differ in atom names"
    check_units(c16.residues[0])

    seg = [segment_of_unit(unit_of_local(i % common.C16_NATOMS)) for i in range(c16.n_atoms)]
    has_c6 = c6.n_atoms > 0   # pure C16 has no C6 group
    groups = [("System", list(u.atoms.indices)), ("C16", list(c16.indices))]
    groups += [("C6", list(c6.indices))] if has_c6 else []
    groups += [("s%d" % s, [a for a, g in zip(c16.indices, seg) if g == s]) for s in range(1, 9)]
    write_ndx(os.path.join(run_dir, "index.ndx"), groups)

    top = open(os.path.join(data_dir, "topol.top")).read()
    incl = set(re.findall(r'#include\s+"([^"]+)"', top))
    assert incl == INCLUDES, incl
    with open(os.path.join(run_dir, "topol.top"), "w") as f:
        f.write(top)
    nrexcl = {}
    for resname, itp in (("HDX", "HDX_lopls.itp"), (C6_RESNAME, "HEX_lopls.itp")):
        res = u.select_atoms("resname %s" % resname).residues
        if len(res) == 0:   # included by topol.top but no molecules (pure C16): copy as is
            shutil.copyfile(os.path.join(data_dir, itp), os.path.join(run_dir, itp))
            continue
        nrexcl[resname] = max_bond_distance(res[0].atoms.n_atoms, local_bonds(res[0]))
        copy_itp_with_nrexcl(os.path.join(data_dir, itp), os.path.join(run_dir, itp),
                             resname, nrexcl[resname])
    ff = os.path.join(run_dir, "oplsaa.ff")
    if not os.path.islink(ff):
        os.symlink(os.path.join(os.path.abspath(data_dir), "oplsaa.ff"), ff)
    for name, grps in (("rerun_seg.mdp", SEG_GROUPS), ("rerun_two.mdp", TWO_GROUPS)):
        grps = [g for g in grps if has_c6 or g != "C6"]
        with open(os.path.join(run_dir, name), "w") as f:
            f.write(rerun_mdp(os.path.join(data_dir, "grompp.mdp"), grps))
    info = {"commit": commit, "data_dir": os.path.abspath(data_dir), "nrexcl": nrexcl,
            "n_C16": n16, "n_C6": c6.n_residues,
            "group_sizes": {g: len(idx) for g, idx in groups}}
    with open(os.path.join(run_dir, "prepare.json"), "w") as f:
        json.dump(info, f, indent=1)
    print(json.dumps(info))


if __name__ == "__main__":
    main()
