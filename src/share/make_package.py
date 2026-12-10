#!/usr/bin/env python3
"""Build the MD data package for the coauthors (owner's ok, 2026-12-10; journal).

Contents: the 12 production systems (src/hv/systems.txt), the RDF files of the manuscript,
the analysis code and method notes at the current commit, a README whose protocol tables
are read from the files (never typed by hand), and a sha256 manifest. The archive is
`tar | pigz`; --verify reads it as a stream and checks every member against the manifest.

Usage:
  make_package.py DATA_ROOT OUT_DIR NAME   build OUT_DIR/NAME.tar.gz (+ .sha256)
  make_package.py --verify ARCHIVE         check the archive against its MANIFEST.sha256
Standard library only; Python >= 3.6.
"""
import glob
import hashlib
import io
import os
import re
import subprocess
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SYSTEMS = os.path.join(REPO, "src", "hv", "systems.txt")
CODE = ["src/abc", "src/hv", "docs/md-abc.md", "docs/md-hv.md"]
REQUIRED = ["topol.tpr", "traj_comp.xtc", "ener.edr", "topol.top", "HEX_lopls.itp",
            "HDX_lopls.itp", "grompp.mdp", "steep.mdp", "equil.mdp", "confout.gro", "md.log"]
OPTIONAL = ["equil-npt.mdp"]
# Job 3271: topol.tpr and md.log were overwritten on 2026-05-18 while preparing an
# energy-group rerun; the production files are the GROMACS backups (checked 2026-12-10 with
# gmx dump: one energy group, parameters equal to the production log).
RENAME = {"3271": {"topol.tpr": "#topol.tpr.1#", "md.log": "#md.log.1#"}}
MDLOG_KEYS = ["integrator", "dt", "nsteps", "nstxout-compressed", "nstenergy", "tcoupl",
              "pcoupl", "pcoupltype", "tau-p", "coulombtype", "rcoulomb", "vdw-type",
              "vdw-modifier", "rvdw", "DispCorr", "constraint-algorithm"]
MDP_KEYS = ["integrator", "dt", "nsteps", "emtol", "tcoupl", "tau-t", "ref-t", "pcoupl",
            "tau-p", "ref-p", "compressibility", "gen-vel", "gen-temp", "continuation",
            "constraints"]
N_ATOMS = {"HDX": 50, "HEX": 20}


def die(msg):
    sys.exit("make_package: " + msg)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def read_systems():
    rows = []
    with open(SYSTEMS) as fh:
        for line in fh:
            if line.strip() and not line.startswith("#"):
                t, x, job, log, n16, n6, refp = line.split()
                rows.append(dict(T=t, x=x, job=job, n16=int(n16), n6=int(n6), refp=refp))
    if len(rows) != 12:
        die("expected 12 systems in %s, found %d" % (SYSTEMS, len(rows)))
    return rows


def mdlog_params(path):
    with open(path, errors="replace") as fh:
        lines = fh.read().splitlines()
    out = {}
    for key in MDLOG_KEYS:
        pat = re.compile(r"^\s+%s\s+=\s+(\S+)\s*$" % re.escape(key))
        vals = [m.group(1) for m in map(pat.match, lines) if m]
        if not vals:
            die("%s: %s not found" % (path, key))
        out[key] = vals[0]
    for key in ("ref-t", "tau-t"):
        vals = [ln.split(":", 1)[1].split() for ln in lines if re.match(r"^\s+%s:" % key, ln)]
        if not vals:
            die("%s: %s not found" % (path, key))
        out[key] = " ".join(vals[0])
    for key in ("ref-p", "compressibility"):
        diag = []
        for ln in lines:
            m = re.match(r"^\s+%s\[\s*(\d)\]=\{(.+)\}" % re.escape(key), ln)
            if m and len(diag) < 3:
                diag.append(float(m.group(2).split(",")[int(m.group(1))]))
        if len(diag) != 3 or len(set(diag)) != 1:
            die("%s: %s not found or not isotropic (%s)" % (path, key, diag))
        out[key] = "%g" % diag[0]
    m = re.search(r"^GROMACS:\s+gmx mdrun, version (\S+)", "\n".join(lines), re.M)
    if not m:
        die("%s: GROMACS version line not found" % path)
    out["version"] = m.group(1)
    m = re.search(r"There are:\s+(\d+) Atoms", "\n".join(lines))
    out["atoms"] = m.group(1) if m else "not in log"
    out["finished"] = "yes" if any("Finished mdrun" in ln for ln in lines) else "NO"
    return out


def mdp_params(path):
    out = {}
    with open(path, errors="replace") as fh:
        for line in fh:
            s = line.split(";", 1)[0]
            if "=" in s:
                k, v = s.split("=", 1)
                k = k.strip().lower().replace("_", "-")
                if k in MDP_KEYS:
                    if k in out:
                        die("%s: %s defined twice" % (path, k))
                    out[k] = v.strip()
    return out


def job_phases(run_dir):
    scripts = [p for p in glob.glob(os.path.join(run_dir, "script-epyc*"))]
    if len(scripts) != 1:
        die("%s: expected one script-epyc* job script, found %s" % (run_dir, scripts))
    seq = []
    with open(scripts[0]) as fh:
        for line in fh:
            if not line.lstrip().startswith("#"):
                seq += re.findall(r"grompp -f (\S+)", line)
    return " -> ".join(seq), os.path.basename(scripts[0])


def molecules(path):
    counts, inside = {}, False
    with open(path, errors="replace") as fh:
        for line in fh:
            s = line.split(";", 1)[0].strip()
            if s.startswith("["):
                inside = s.strip("[] ").lower() == "molecules"
            elif inside and s:
                name, n = s.split()[:2]
                counts[name] = counts.get(name, 0) + int(n)
    return counts


def split_common(rows, keys):
    """Keys whose value is the same in every row (common) and those that vary."""
    common = [k for k in keys if len({r.get(k, "-") for r in rows}) == 1]
    return common, [k for k in keys if k not in common]


def md_table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return out


def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args), stdout=subprocess.PIPE,
                          check=True).stdout


def build(data_root, out_dir, name):
    if git("status", "--porcelain").strip():
        die("work tree is dirty; commit first")
    commit = git("rev-parse", "HEAD").decode().strip()
    stage = os.path.join(out_dir, "stage")
    top = os.path.join(stage, name)
    if os.path.exists(top) or os.path.exists(os.path.join(out_dir, name + ".tar.gz")):
        die("%s or its archive exists; choose a new NAME or OUT_DIR" % top)
    os.makedirs(top)
    systems = read_systems()
    info = []
    for s in systems:
        rel = os.path.join(s["T"], s["x"], s["job"])
        src, dst = os.path.join(data_root, rel), os.path.join(top, rel)
        os.makedirs(dst)
        ren = RENAME.get(s["job"], {})
        for f in REQUIRED + OPTIONAL:
            p = os.path.join(src, ren.get(f, f))
            if not os.path.isfile(p):
                if f in OPTIONAL:
                    continue
                die("missing %s" % p)
            os.symlink(p, os.path.join(dst, f))
        ff = os.path.join(src, "oplsaa.ff")
        os.makedirs(os.path.join(dst, "oplsaa.ff"))
        for p in sorted(glob.glob(os.path.join(ff, "*"))):
            if not os.path.basename(p).startswith("._") and os.path.isfile(p):
                os.symlink(p, os.path.join(dst, "oplsaa.ff", os.path.basename(p)))
        # checks: production tpr written before the trajectory, log ends with it
        tpr, xtc, log = (os.path.join(dst, f) for f in ("topol.tpr", "traj_comp.xtc", "md.log"))
        if not os.path.getmtime(tpr) < os.path.getmtime(xtc):
            die("%s: topol.tpr is newer than traj_comp.xtc" % rel)
        if abs(os.path.getmtime(log) - os.path.getmtime(xtc)) > 120:
            die("%s: md.log and traj_comp.xtc do not end together" % rel)
        p = mdlog_params(log)
        p["constraints"] = mdp_params(os.path.join(dst, "grompp.mdp")).get("constraints", "-")
        if p["finished"] != "yes":
            die("%s: md.log has no 'Finished mdrun'" % rel)
        mol = molecules(os.path.join(dst, "topol.top"))
        if mol.get("HDX", 0) != s["n16"] or mol.get("HEX", 0) != s["n6"]:
            die("%s: [ molecules ] %s differs from %s" % (rel, mol, SYSTEMS))
        natoms = sum(N_ATOMS[k] * v for k, v in mol.items())
        if p["atoms"] != "not in log" and int(p["atoms"]) != natoms:
            die("%s: %s atoms in md.log, %d from the topology" % (rel, p["atoms"], natoms))
        phases, script = job_phases(src)
        eq = {os.path.splitext(f)[0]: mdp_params(os.path.join(dst, f))
              for f in ("steep.mdp", "equil.mdp", "equil-npt.mdp")
              if os.path.exists(os.path.join(dst, f))}
        info.append(dict(s, rel=rel, log=p, natoms=natoms, phases=phases, script=script,
                         eq=eq, ff=len(os.listdir(os.path.join(dst, "oplsaa.ff")))))
    if len({i["phases"] for i in info}) != 1:
        die("job scripts differ in their grompp sequence: %s"
            % {i["rel"]: i["phases"] for i in info})
    rdf = []
    for t in sorted({s["T"] for s in systems}):
        for x in sorted({s["x"] for s in systems}):
            parent = os.path.join(data_root, t, x)
            dirs = [d for d in glob.glob(os.path.join(parent, "rdf_segs*")) if os.path.isdir(d)]
            ndx = glob.glob(os.path.join(parent, "rdf_segments*.ndx"))
            if not dirs and not ndx:
                continue
            if len(dirs) != 1 or len(ndx) != 1:
                die("%s: expected one rdf_segs* dir and one rdf_segments*.ndx" % parent)
            dd = os.path.join(top, t, x, os.path.basename(dirs[0]))
            os.makedirs(dd)
            xvg = sorted(glob.glob(os.path.join(dirs[0], "*.xvg")))
            for p in xvg:
                os.symlink(p, os.path.join(dd, os.path.basename(p)))
            os.symlink(ndx[0], os.path.join(top, t, x, os.path.basename(ndx[0])))
            rdf.append((t, x, os.path.basename(dirs[0]), len(xvg), os.path.basename(ndx[0])))
    code = tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", "HEAD", *CODE)))
    code.extractall(os.path.join(top, "analysis"))
    with open(os.path.join(top, "analysis", "COMMIT"), "w") as fh:
        fh.write(commit + "\n")
    with open(os.path.join(top, "README.md"), "w") as fh:
        fh.write(readme(name, commit, info, rdf))
    files = []
    for root, _, fs in os.walk(top):
        files += [os.path.relpath(os.path.join(root, f), top) for f in fs]
    files.sort()
    with open(os.path.join(top, "MANIFEST.sha256"), "w") as fh:
        for f in files:
            fh.write("%s  %s\n" % (sha256(os.path.join(top, f)), f))
    archive = os.path.join(out_dir, name + ".tar.gz")
    with open(archive, "wb") as out:
        tar = subprocess.Popen(["tar", "-C", stage, "--dereference", "--sort=name",
                                "--owner=0", "--group=0", "--numeric-owner", "-cf", "-", name],
                               stdout=subprocess.PIPE)
        pigz = subprocess.Popen(["pigz", "-p", "16"], stdin=tar.stdout, stdout=out)
        tar.stdout.close()
        if pigz.wait() != 0 or tar.wait() != 0:
            die("tar | pigz failed")
    digest = sha256(archive)
    with open(archive + ".sha256", "w") as fh:
        fh.write("%s  %s\n" % (digest, os.path.basename(archive)))
    print("files in manifest: %d (+ MANIFEST.sha256)" % len(files))
    print("archive: %s (%d bytes)" % (archive, os.path.getsize(archive)))
    print("sha256:  %s" % digest)
    print("commit:  %s" % commit)


def readme(name, commit, info, rdf):
    L = ["# %s" % name, "",
         "Molecular dynamics of n-hexane (C6, residue HEX) + n-hexadecane (C16, residue HDX),",
         "L-OPLS-AA, at 298 K and 370 K; x_C16 = 0, 0.2, 0.4, 0.6, 0.8, 1.",
         "The 12 production runs used in the manuscript, the segment RDF files computed from",
         "them (`gmx rdf`), and the analysis code. Every table below is read from the files in this package by",
         "`make_package.py` (commit `%s`); nothing in them was typed by hand." % commit, "",
         "## Layout", "",
         "- `<T>/c_XX/<job>/`: one production run; XX = 100 x_C16; `<job>` is the Slurm job",
         "  ID of the run. Same layout as the original directories, so the analysis code can",
         "  take the unpacked package as its data root.",
         "- Per run: `topol.tpr`, `traj_comp.xtc`, `ener.edr` (production), `topol.top`,",
         "  `HEX_lopls.itp`, `HDX_lopls.itp`, `oplsaa.ff/`, `confout.gro` (last frame), `md.log`",
         "  (production log), and the input files `steep.mdp`, `equil.mdp`, `grompp.mdp`",
         "  (production) and, at 298 K only, `equil-npt.mdp`.",
         "- `<T>/c_XX/rdf_segs*/` and `<T>/c_XX/rdf_segments*.ndx`: RDF files (below).",
         "- `analysis/`: code and method notes (below).",
         "- `MANIFEST.sha256`: checksums of every file. Check with `sha256sum -c MANIFEST.sha256`",
         "  (Linux) or `shasum -a 256 -c MANIFEST.sha256` (macOS).",
         "- Not included: checkpoints, `traj.trr` (last frame only), energy-group rerun files,",
         "  job scripts and Slurm outputs.", "",
         "## Systems", ""]
    L += md_table(["T", "x_C16", "directory", "N_C16", "N_C6", "atoms", "md.log finished"],
                  [[i["T"], "%.1f" % (int(i["x"][2:]) / 100.0), "`%s`" % i["rel"],
                    str(i["n16"]), str(i["n6"]), str(i["natoms"]), i["log"]["finished"]]
                   for i in info])
    L += ["", "## Protocol", "",
          "Phases, from the `grompp -f` lines of the job script of every run (`%s`): %s."
          % ("script-epyc*", info[0]["phases"]),
          "`equil-npt.mdp` is present in the 298 K directories but is not called by the job",
          "script.", "",
          "### Production (from `md.log`)", ""]
    keys = ["version"] + MDLOG_KEYS + ["constraints", "ref-t", "tau-t", "ref-p",
                                       "compressibility"]
    logs = [i["log"] for i in info]
    common, vary = split_common(logs, keys)
    L += ["Same in all 12 runs: " + "; ".join("%s = %s" % (k, logs[0][k]) for k in common)
          + ".", ""]
    if vary:
        L += md_table(["T", "x_C16", "job"] + vary,
                      [[i["T"], "%.1f" % (int(i["x"][2:]) / 100.0), i["job"]]
                       + [i["log"][k] for k in vary] for i in info])
    L += ["", "Units: dt, tau-t, tau-p in ps; ref-t in K; ref-p in bar; compressibility in",
          "1/bar; rcoulomb, rvdw in nm. ref-p and compressibility are isotropic (diagonal).",
          "`constraints` is read from `grompp.mdp` (md.log does not print it).", ""]
    for ph in ("steep", "equil", "equil-npt"):
        rows = [i for i in info if ph in i["eq"]]
        L += ["### `%s.mdp` (input file; %d runs)" % (ph, len(rows)), ""]
        pk = [k for k in MDP_KEYS if any(k in i["eq"][ph] for i in rows)]
        common, vary = split_common([i["eq"][ph] for i in rows], pk)
        L += ["Same in these runs: " + "; ".join("%s = %s" % (k, rows[0]["eq"][ph].get(k, "-"))
                                                for k in common) + ".", ""]
        if vary:
            L += md_table(["T", "x_C16", "job"] + vary,
                          [[i["T"], "%.1f" % (int(i["x"][2:]) / 100.0), i["job"]]
                           + [i["eq"][ph].get(k, "-") for k in vary] for i in rows])
            L += [""]
    L += ["Values hold where a comment in an mdp file disagrees with them (some `nsteps`",
          "comments do).", "",
          "## Notes", "",
          "- Job 3271 (298 K, x_C16 = 0): `topol.tpr` and `md.log` here are the production",
          "  files. In the original directory they were overwritten on 2026-05-18 while an",
          "  energy-group rerun was prepared; the production files were the GROMACS backups",
          "  `#topol.tpr.1#` and `#md.log.1#` (checked with `gmx dump`: one energy group and the",
          "  same parameters as the production log).",
          "- The barostat and ref-p differ between runs (production table above).", "",
          "## RDF files", "",
          "As produced for the manuscript with `gmx rdf`; the command line (reference group,",
          "selection, start time, bin, rmax) is in the header of each `.xvg`. One average over",
          "the analysed time, no uncertainty.",
          "Index group `HDX_C16_term` holds local atom 46 of each C16 molecule, which is H46 on",
          "C15 in `HDX_lopls.itp`; C16 is local atom 47. `HDX_C1_term` holds atom 1 (C1).", ""]
    L += md_table(["T", "directory", "xvg files", "index"],
                  [[t, "`%s/%s/%s`" % (t, x, d), str(n), "`%s`" % ndx] for t, x, d, n, ndx in rdf])
    L += ["", "## Analysis code (`analysis/`)", "",
          "Exported with `git archive` from commit `%s` (also in `analysis/COMMIT`)." % commit,
          "- `src/abc/`: A, per-segment intermolecular LJ energy along C16 (energy-group",
          "  rerun); B, orientational correlation P2(r) of C16 end-to-end vectors; C,",
          "  trans/gauche populations of the C16 backbone. Method: `docs/md-abc.md`.",
          "- `src/hv/`: H^E, V^E and box statistics from `ener.edr`, with block-averaging",
          "  errors. Method: `docs/md-hv.md`.",
          "- Python: MDAnalysis 2.10.0, numpy 2.4.6, pyedr 0.8.0 (the versions used). A also",
          "  needs GROMACS 2024.1 (`gmx grompp`, `gmx mdrun -rerun`).",
          "- Run from `analysis/` (it plays the repository root); the run scripts take the data",
          "  root as an argument (`src/hv/run_hv.sh <root> check|all`, `src/abc/run_bc.sh <root>`,",
          "  `src/abc/a_prepare_all.sh <root> <run_dir>`): give the unpacked package. Outputs go",
          "  to `runs/` under `analysis/`.",
          "- The scripts record `git rev-parse HEAD` and refuse uncommitted changes, so they need",
          "  a git repository: `git init && git add -A && git commit -m import` inside",
          "  `analysis/` is enough.",
          "- Module names and Slurm scripts (`*.sbatch`) are specific to our cluster.",
          "- The method notes refer to project files that are not included (claims, journal,",
          "  decision records); the method itself is complete in the notes.",
          "- Tests: `test_*.py` in each folder (synthetic data).", ""]
    return "\n".join(L)


def verify(archive):
    digests, manifest = {}, None
    with tarfile.open(archive, mode="r|gz") as tar:
        for m in tar:
            if not m.isfile():
                continue
            fh = tar.extractfile(m)
            rel = m.name.split("/", 1)[1]
            if rel == "MANIFEST.sha256":
                manifest = fh.read().decode()
                continue
            h = hashlib.sha256()
            for chunk in iter(lambda: fh.read(1 << 22), b""):
                h.update(chunk)
            digests[rel] = h.hexdigest()
    if manifest is None:
        die("no MANIFEST.sha256 in the archive")
    want = {}
    for ln in manifest.splitlines():
        digest, rel = ln.split("  ", 1)
        want[rel] = digest
    missing = sorted(set(want) - set(digests))
    extra = sorted(set(digests) - set(want))
    bad = sorted(k for k in set(want) & set(digests) if want[k] != digests[k])
    print("members: %d; manifest entries: %d; missing %d; extra %d; mismatched %d"
          % (len(digests), len(want), len(missing), len(extra), len(bad)))
    for k in missing[:5] + extra[:5] + bad[:5]:
        print("  " + k)
    if missing or extra or bad:
        die("verify FAILED")
    print("verify OK")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--verify":
        verify(sys.argv[2])
    elif len(sys.argv) == 4:
        build(os.path.abspath(os.path.expanduser(sys.argv[1])), os.path.abspath(sys.argv[2]),
              sys.argv[3])
    else:
        die(__doc__)
