#!/usr/bin/env python3
"""H^E/V^E replicas at 298 K (docs/md-hv-rep.md): build, pack, check and submit the runs.

Standard library only, Python >= 3.6 (headnode /usr/bin/python3); run from anywhere.
  prepare <data_root> <runs_dir>   18 run dirs 298K_c_XX_rN: topology, mdp, pack.inp, manifest
  pack <run_dir>                   Packmol (env of the machine YAML), then start.gro
  bench <data_root> <runs_dir>     <runs_dir>/bench: MPI x OpenMP layouts on n12 + grompp checks
  jobs <runs_dir> --ranks R --cores-per-rank PE --omp T --npme P --time HH:MM:SS
  check <data_root> <runs_dir>     every run dir against its sources, templates and the others
  submit <runs_dir> [--bench]      sbatch from each run dir; the job ID goes into manifest.json
<data_root> = ~/aveiro/murilo (read-only, ADR-0008). prepare, bench, jobs and submit refuse a
dirty tree; prepare, bench and jobs record the commit, submit requires HEAD to equal it.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import machine_config as MC  # noqa: E402

T = "298K"
REPLICAS = (1, 2, 3)
SEED_BASE = 29800          # seed = SEED_BASE + 100 r + i, i = row of the system in systems.txt
BOX_NM = 7.0               # Packmol box edge (~63% of the liquid density; HV-1 <L> 5.98-6.00 nm)
TOLERANCE_A = 2.0          # Packmol tolerance, as the original pack.inp
PARTITION = "EPYC_9734"    # n12; must be listed in the machine YAML
MOL_PDB_DIR = "298K/c_60"  # HDX.pdb, HEX.pdb: identical in the six 298 K dirs (md5, 2026-12-13)
BENCH_SOURCE = "298K/c_100/3265"   # equilibrated start of the largest system, for the benchmark
BENCH_SEED = 1
MDPS = ("em", "npt_eq", "prod")
SYSTEMS_TXT = os.path.join(REPO, "src", "hv", "systems.txt")
# prod.mdp against the production mdp of job 3275 (comments and blanks ignored)
PROD_SOURCE = "298K/c_60/3275/grompp.mdp"
PROD_EXPECTED_DIFF = ({"energygrps"}, {"ld-seed"})   # (only in source, only in ours)
# (R, cores per rank, OpenMP threads, npme); OMP = 2 x PE uses both hardware threads of a core
LAYOUTS = ((1, 56, 56, 0), (4, 14, 14, 0), (8, 7, 7, 0), (14, 4, 4, -1), (14, 4, 4, 2),
           (28, 2, 2, -1), (8, 7, 14, 0),
           (1, 64, 64, 0), (4, 16, 16, 0), (8, 8, 8, 0), (16, 4, 4, -1), (16, 4, 4, 4),
           (32, 2, 2, -1), (32, 2, 2, 5), (8, 8, 16, 0))
BENCH_CORES = 64
BENCH_NSTEPS = 30000


class SetupError(Exception):
    pass


# ---------- pure helpers (tested in test_hv_rep.py) ----------
def seed_of(r, i):
    return SEED_BASE + 100 * r + i


def run_name(x, r):
    return "{}_{}_r{}".format(T, x, r)


def render(template, seed):
    return template.replace("@SEED@", str(seed))


def _sections(text):
    """Yield (section, line) for the non-comment lines of a GROMACS topology file."""
    sec = None
    for raw in text.splitlines():
        line = raw.split(";", 1)[0].strip()
        if not line:
            continue
        m = re.match(r"^\[\s*(\w+)\s*\]$", line)
        if m:
            sec = m.group(1)
            continue
        yield sec, line


def top_molecules(text):
    """[(name, count)] of the [ molecules ] section, in order."""
    return [(ln.split()[0], int(ln.split()[1])) for sec, ln in _sections(text)
            if sec == "molecules"]


def top_includes(text):
    return [m.group(1) for m in re.finditer(r'^\s*#include\s+"([^"]+)"', text, re.M)]


def itp_molecules(text):
    """{moleculetype name: [atom names]} of an itp file."""
    out, name = {}, None
    for sec, ln in _sections(text):
        if sec == "moleculetype":
            name = ln.split()[0]
            out[name] = []
        elif sec == "atoms" and name is not None:
            out[name].append(ln.split()[4])
    return out


def pack_inp(molecules, seed, box_nm=BOX_NM, tol=TOLERANCE_A):
    edge = "{:.1f}".format(10 * box_nm)
    lines = ["tolerance {:.1f}".format(tol), "filetype pdb", "output packed.pdb",
             "seed {}".format(seed), "pbc 0. 0. 0. {0} {0} {0}".format(edge), ""]
    for name, count in molecules:
        lines += ["structure {}.pdb".format(name), "  number {}".format(count),
                  "end structure", ""]
    return "\n".join(lines)


def pdb_to_gro(pdb_text, molecules, names, box_nm, title):
    """GROMACS .gro from Packmol output: atom names from the itp, coordinates in nm."""
    xyz = [(float(l[30:38]), float(l[38:46]), float(l[46:54]))
           for l in pdb_text.splitlines() if l.startswith(("ATOM", "HETATM"))]
    want = sum(c * len(names[n]) for n, c in molecules)
    if len(xyz) != want:
        raise SetupError("packed.pdb has {} atoms, topology {}".format(len(xyz), want))
    out, k, res = [title, "{:5d}".format(want)], 0, 0
    for name, count in molecules:
        for _ in range(count):
            res += 1
            for atom in names[name]:
                x, y, z = (c / 10.0 for c in xyz[k])
                k += 1
                out.append("{:5d}{:<5s}{:>5s}{:5d}{:8.3f}{:8.3f}{:8.3f}".format(
                    res % 100000, name, atom, k % 100000, x, y, z))
    out.append("{0:10.5f}{0:10.5f}{0:10.5f}".format(box_nm))
    return "\n".join(out) + "\n"


def mdp_params(text):
    """{key: value} of an mdp, comments dropped, '_' and '-' in keys unified."""
    out = {}
    for raw in text.splitlines():
        line = raw.split(";", 1)[0].strip()
        if "=" in line:
            k, v = (s.strip() for s in line.split("=", 1))
            out[k.lower().replace("_", "-")] = " ".join(v.split())
    return out


def mdp_diff(a, b):
    """(keys only in a, keys only in b, keys with different values)."""
    pa, pb = mdp_params(a), mdp_params(b)
    return (set(pa) - set(pb), set(pb) - set(pa),
            {k for k in set(pa) & set(pb) if pa[k] != pb[k]})


def job_script(name, partition, modules, layout, time, commit):
    r, pe, omp, npme = layout
    return "\n".join([
        "#!/bin/bash",
        "#SBATCH --job-name=hvr-{}".format(name.replace(T + "_", "")),
        "#SBATCH -p {}".format(partition),
        "#SBATCH -N 1",
        "#SBATCH --ntasks={}".format(r),
        "# CR_CORE with 2 hardware threads per core: {} cores per rank".format(pe),
        "#SBATCH --cpus-per-task={}".format(2 * pe),
        "#SBATCH --time={}".format(time),
        "#SBATCH --output=slurm-%j.out",
        "#SBATCH --error=slurm-%j.err",
        "# Generated by src/hv_rep/setup_hv_rep.py at commit {} (docs/md-hv-rep.md).".format(
            commit),
        "set -euo pipefail",
        'cd "$SLURM_SUBMIT_DIR"',
        "type module > /dev/null 2>&1 || source /etc/profile.d/lmod.sh",
        "module purge",
        "module load {}".format(modules),
        'gmx_mpi --version 2>/dev/null | grep -q "GROMACS version: *2024.1" '
        '|| { echo "gmx 2024.1 not loaded"; exit 1; }',
        'echo "$(date \'+%F %T\') job $SLURM_JOB_ID on $(hostname)" >> run.log',
        "bash ./run_one.sh {} {} {} {}".format(r, pe, omp, npme),
        ""])


# ---------- I/O helpers ----------
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def tree_sha256(path):
    """sha256 over the sorted (relative path, file sha256) of a directory."""
    h = hashlib.sha256()
    for root, dirs, files in os.walk(path):
        dirs.sort()
        for f in sorted(files):
            p = os.path.join(root, f)
            h.update("{}\0{}\n".format(os.path.relpath(p, path), sha256(p)).encode())
    return h.hexdigest()


def read(path):
    with open(path) as f:
        return f.read()


def write(path, text):
    with open(path, "w") as f:
        f.write(text)


def git(*args):
    p = subprocess.run(["git", "-C", REPO] + list(args), stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, universal_newlines=True)
    if p.returncode:
        raise SetupError("git {}: {}".format(" ".join(args), p.stderr.strip()))
    return p.stdout.strip()


def clean_commit():
    if git("status", "--porcelain"):
        raise SetupError("dirty work tree: commit first")
    return git("rev-parse", "HEAD")


def machine():
    cfg = MC.load(MC.detect(REPO), REPO)
    if PARTITION not in cfg["partitions"]:
        raise SetupError("partition {} not in the machine YAML".format(PARTITION))
    if cfg["modules"]["gromacs"] == MC.UNKNOWN:
        raise SetupError("modules.gromacs is unknown in the machine YAML")
    return cfg


def packmol_bin(cfg):
    if "packmol" not in cfg["python"]["envs"]:
        raise SetupError("env packmol not listed in the machine YAML")
    base = os.path.dirname(os.path.dirname(os.path.dirname(cfg["python"]["conda_sh"])))
    path = os.path.join(base, "envs", "packmol", "bin", "packmol")
    if not os.access(path, os.X_OK):
        raise SetupError("no packmol at {}".format(path))
    return path


def read_systems():
    rows = []
    for line in read(SYSTEMS_TXT).splitlines():
        f = line.split()
        if f and not f[0].startswith("#") and f[0] == T:
            rows.append({"x": f[1], "job": f[2], "n16": int(f[4]), "n6": int(f[5]),
                         "ref_p": f[6]})
    if len(rows) != 6:
        raise SetupError("expected 6 systems at {} in {}".format(T, SYSTEMS_TXT))
    return rows


def run_dirs(runs_dir):
    out = []
    for i, s in enumerate(read_systems()):
        for r in REPLICAS:
            out.append((i, s, r, os.path.join(runs_dir, run_name(s["x"], r))))
    return out


def topo_files(src):
    """Files a run copies from a production dir: topol.top and its included itp files."""
    top = read(os.path.join(src, "topol.top"))
    return ["topol.top"] + [f for f in top_includes(top) if not f.startswith("./oplsaa.ff")]


def load_manifest(d):
    return json.loads(read(os.path.join(d, "manifest.json")))


def save_manifest(d, m):
    write(os.path.join(d, "manifest.json"), json.dumps(m, indent=1, sort_keys=True) + "\n")


# ---------- subcommands ----------
def prepare(data_root, runs_dir):
    commit = clean_commit()
    machine()
    mol_dir = os.path.join(data_root, MOL_PDB_DIR)
    made = []
    for i, s, r, d in run_dirs(runs_dir):
        if os.path.exists(d):
            raise SetupError("{} exists; not overwritten".format(d))
    for i, s, r, d in run_dirs(runs_dir):
        src = os.path.join(data_root, T, s["x"], s["job"])
        os.makedirs(d)
        sources = {}
        for f in topo_files(src):
            shutil.copy2(os.path.join(src, f), d)
            sources[f] = sha256(os.path.join(src, f))
        shutil.copytree(os.path.join(src, "oplsaa.ff"), os.path.join(d, "oplsaa.ff"))
        sources["oplsaa.ff"] = tree_sha256(os.path.join(src, "oplsaa.ff"))
        mols = top_molecules(read(os.path.join(d, "topol.top")))
        if dict(mols) != {k: v for k, v in (("HDX", s["n16"]), ("HEX", s["n6"])) if v}:
            raise SetupError("{}: [molecules] {} vs systems.txt".format(d, mols))
        for name, _ in mols:
            shutil.copy2(os.path.join(mol_dir, name + ".pdb"), d)
            sources[name + ".pdb"] = sha256(os.path.join(mol_dir, name + ".pdb"))
        seed = seed_of(r, i)
        write(os.path.join(d, "pack.inp"), pack_inp(mols, seed))
        for m in MDPS:
            write(os.path.join(d, m + ".mdp"), render(read(os.path.join(HERE, "mdp", m + ".mdp")),
                                                     seed))
        shutil.copy2(os.path.join(HERE, "run_one.sh"), d)
        save_manifest(d, {"experiment": "docs/md-hv-rep.md", "name": os.path.basename(d),
                          "T": T, "x": s["x"], "replica": r, "seed": seed, "n16": s["n16"],
                          "n6": s["n6"], "box_nm": BOX_NM, "source_dir": src,
                          "sources": sources, "commit_prepare": commit})
        made.append(os.path.basename(d))
    print("prepared {} run dirs in {} at {}".format(len(made), runs_dir, commit[:12]))


def pack(run_dir):
    cfg = machine()
    pm = packmol_bin(cfg)
    if os.path.exists(os.path.join(run_dir, "start.gro")):
        raise SetupError("{}: start.gro exists".format(run_dir))
    with open(os.path.join(run_dir, "pack.inp")) as fin, \
            open(os.path.join(run_dir, "pack.log"), "w") as fout:
        rc = subprocess.run([pm], stdin=fin, stdout=fout, stderr=subprocess.STDOUT,
                            cwd=run_dir).returncode
    log = read(os.path.join(run_dir, "pack.log"))
    if rc or "Success!" not in log:
        raise SetupError("{}: packmol failed (rc {}), see pack.log".format(run_dir, rc))
    top = read(os.path.join(run_dir, "topol.top"))
    names = {}
    for f in top_includes(top):
        if not f.startswith("./oplsaa.ff"):
            names.update(itp_molecules(read(os.path.join(run_dir, f))))
    m = load_manifest(run_dir)
    gro = pdb_to_gro(read(os.path.join(run_dir, "packed.pdb")), top_molecules(top), names,
                     m["box_nm"], "{} seed {}".format(m["name"], m["seed"]))
    write(os.path.join(run_dir, "start.gro"), gro)
    version = re.search(r"Version\s+(\S+)", log)
    m["packmol"] = {"binary": pm, "version": version.group(1) if version else "unknown",
                    "start_gro_sha256": sha256(os.path.join(run_dir, "start.gro"))}
    save_manifest(run_dir, m)
    print("{}: start.gro written".format(run_dir))


def bench(data_root, runs_dir):
    commit = clean_commit()
    cfg = machine()
    b = os.path.join(runs_dir, "bench")
    if os.path.exists(b):
        raise SetupError("{} exists; not overwritten".format(b))
    src = os.path.join(data_root, BENCH_SOURCE)
    os.makedirs(b)
    for f in topo_files(src):
        shutil.copy2(os.path.join(src, f), b)
    shutil.copytree(os.path.join(src, "oplsaa.ff"), os.path.join(b, "oplsaa.ff"))
    shutil.copy2(os.path.join(src, "confout.gro"), os.path.join(b, "bench_start.gro"))
    write(os.path.join(b, "prod.mdp"), render(read(os.path.join(HERE, "mdp", "prod.mdp")),
                                              BENCH_SEED))
    write(os.path.join(b, "layouts.txt"), "".join("{} {} {} {}\n".format(*l) for l in LAYOUTS))
    names = " ".join(run_name(s["x"], r) for i, s, r, d in run_dirs(runs_dir))
    lines = [
        "#!/bin/bash",
        "#SBATCH --job-name=hvr-bench",
        "#SBATCH -p {}".format(PARTITION),
        "#SBATCH -N 1",
        "#SBATCH --ntasks={}".format(BENCH_CORES),
        "# CR_CORE with 2 hardware threads per core: one core per task",
        "#SBATCH --cpus-per-task=2",
        "#SBATCH --time=01:30:00",
        "#SBATCH --output=slurm-%j.out",
        "#SBATCH --error=slurm-%j.err",
        "# Generated by src/hv_rep/setup_hv_rep.py at commit {} (docs/md-hv-rep.md).".format(
            commit),
        "# 1) grompp -maxwarn 0 of em.mdp and npt_eq.mdp in every run dir (outputs here);",
        "# 2) production mdp on the equilibrated box of job 3265, {} steps per layout.".format(
            BENCH_NSTEPS),
        "set -uo pipefail",
        'cd "$SLURM_SUBMIT_DIR"; B=$PWD',
        "type module > /dev/null 2>&1 || source /etc/profile.d/lmod.sh",
        "module purge",
        "module load {}".format(cfg["modules"]["gromacs"]),
        'gmx_mpi --version 2>/dev/null | grep -E "GROMACS version|SIMD instructions"',
        "mpirun --version | head -n 1",
        'echo "job $SLURM_JOB_ID on $(hostname) $(date)"',
        "mkdir -p checks",
        "for n in {}; do".format(names),
        "  for s in em npt_eq; do",
        '    if (cd "../$n" && gmx_mpi grompp -f $s.mdp -c start.gro -p topol.top '
        '-o "$B/checks/${n}_$s.tpr" -po "$B/checks/${n}_${s}_out.mdp" -maxwarn 0 '
        '> "$B/checks/${n}_$s.log" 2>&1); then echo "grompp $n $s OK"; '
        'else echo "grompp $n $s FAILED"; fi',
        "  done",
        "done | tee grompp_checks.txt",
        "rm -f checks/*.tpr",
        "gmx_mpi grompp -f prod.mdp -c bench_start.gro -p topol.top -o bench.tpr -maxwarn 0 "
        "> grompp_bench.log 2>&1 || { echo 'grompp bench FAILED'; exit 1; }",
        "while read -r R PE OMP NPME; do",
        "  tag=${R}x${OMP}_pe${PE}_npme${NPME}",
        "  OMP_NUM_THREADS=$OMP mpirun -np $R --map-by slot:PE=$PE --bind-to core "
        "--report-bindings gmx_mpi mdrun -s bench.tpr -deffnm b_$tag -ntomp $OMP -npme $NPME "
        "-nsteps {} -resethway -noconfout < /dev/null > b_$tag.out 2>&1".format(BENCH_NSTEPS),
        '  echo "$tag $(grep -h "^Performance:" b_$tag.log 2>/dev/null || echo FAILED)"',
        "done < layouts.txt | tee bench_summary.txt",
        'echo "ended $(date)"',
        ""]
    write(os.path.join(b, "bench.sh"), "\n".join(lines))
    save_manifest(b, {"experiment": "docs/md-hv-rep.md", "name": "bench", "source_dir": src,
                      "layouts": LAYOUTS, "nsteps": BENCH_NSTEPS, "commit_jobs": commit})
    print("benchmark dir {} at {}".format(b, commit[:12]))


def jobs(runs_dir, layout, time):
    commit = clean_commit()
    cfg = machine()
    r, pe, omp, npme = layout
    if omp not in (pe, 2 * pe):
        raise SetupError("omp must be cores per rank or twice that")
    for i, s, rep, d in run_dirs(runs_dir):
        m = load_manifest(d)
        if "job_id" in m:
            raise SetupError("{}: already submitted (job {})".format(d, m["job_id"]))
        write(os.path.join(d, "job.sh"), job_script(m["name"], PARTITION,
                                                    cfg["modules"]["gromacs"], layout, time,
                                                    commit))
        m.update({"layout": {"ranks": r, "cores_per_rank": pe, "omp": omp, "npme": npme,
                             "time": time}, "commit_jobs": commit})
        save_manifest(d, m)
    print("job.sh written in 18 run dirs: {} x {} ({} cores), npme {}, time {}, commit {}"
          .format(r, omp, r * pe, npme, time, commit[:12]))


def check(data_root, runs_dir):
    fails = []

    def ok(cond, msg):
        if not cond:
            fails.append(msg)
        return cond

    src_prod = read(os.path.join(data_root, PROD_SOURCE))
    ours = read(os.path.join(HERE, "mdp", "prod.mdp"))
    only_src, only_ours, changed = mdp_diff(src_prod, render(ours, 1))
    ok((only_src, only_ours, changed) == PROD_EXPECTED_DIFF + (set(),),
       "prod.mdp vs {}: {} {} {}".format(PROD_SOURCE, only_src, only_ours, changed))
    seeds, jobs_text = set(), set()
    for i, s, r, d in run_dirs(runs_dir):
        n = os.path.basename(d)
        if not ok(os.path.isfile(os.path.join(d, "manifest.json")), n + ": no manifest"):
            continue
        m = load_manifest(d)
        ok(m["seed"] == seed_of(r, i), n + ": seed")
        seeds.add(m["seed"])
        src = os.path.join(data_root, T, s["x"], s["job"])
        for f in topo_files(src):
            ok(sha256(os.path.join(d, f)) == sha256(os.path.join(src, f)), n + ": " + f)
        ok(tree_sha256(os.path.join(d, "oplsaa.ff")) == tree_sha256(os.path.join(src, "oplsaa.ff")),
           n + ": oplsaa.ff")
        for f in MDPS:
            ok(read(os.path.join(d, f + ".mdp")) ==
               render(read(os.path.join(HERE, "mdp", f + ".mdp")), m["seed"]), n + ": " + f)
        ok(read(os.path.join(d, "run_one.sh")) == read(os.path.join(HERE, "run_one.sh")),
           n + ": run_one.sh")
        top = read(os.path.join(d, "topol.top"))
        mols = top_molecules(top)
        ok(read(os.path.join(d, "pack.inp")) == pack_inp(mols, m["seed"]), n + ": pack.inp")
        gro = os.path.join(d, "start.gro")
        if ok(os.path.isfile(gro), n + ": no start.gro"):
            names = {}
            for f in top_includes(top):
                if not f.startswith("./oplsaa.ff"):
                    names.update(itp_molecules(read(os.path.join(d, f))))
            lines = read(gro).splitlines()
            want = [a for name, c in mols for _ in range(c) for a in names[name]]
            ok(int(lines[1]) == len(want) == len(lines) - 3, n + ": start.gro atom count")
            ok([l[10:15].strip() for l in lines[2:-1]] == want, n + ": start.gro atom names")
            ok([float(v) for v in lines[-1].split()] == [m["box_nm"]] * 3, n + ": box")
            ok("Success!" in read(os.path.join(d, "pack.log")), n + ": pack.log")
        js = os.path.join(d, "job.sh")
        if os.path.isfile(js):
            jobs_text.add(re.sub(r"--job-name=\S+", "", read(js)))
    ok(len(seeds) == len(REPLICAS) * 6, "seeds not unique")
    ok(len(jobs_text) <= 1, "job.sh differs between runs beyond the job name")
    for f in fails:
        print("FAIL " + f)
    print("check: {} run dirs, {} failure(s)".format(len(REPLICAS) * 6, len(fails)))
    return not fails


def submit(runs_dir, bench_only):
    head = clean_commit()
    dirs = [os.path.join(runs_dir, "bench")] if bench_only else [d for *_, d in run_dirs(runs_dir)]
    script = "bench.sh" if bench_only else "job.sh"
    for d in dirs:
        m = load_manifest(d)
        if m.get("commit_jobs") != head:
            raise SetupError("{}: job script from {}, HEAD is {}".format(
                d, m.get("commit_jobs"), head))
    for d in dirs:
        m = load_manifest(d)
        if "job_id" in m:
            print("{}: already submitted, job {}".format(os.path.basename(d), m["job_id"]))
            continue
        p = subprocess.run(["sbatch", "--parsable", script], cwd=d, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, universal_newlines=True)
        if p.returncode:
            raise SetupError("{}: sbatch failed: {}".format(d, p.stderr.strip()))
        m["job_id"] = p.stdout.strip().split(";")[0]
        m["submit_commit"] = head
        save_manifest(d, m)
        print("{}: job {}".format(os.path.basename(d), m["job_id"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd")
    for c in ("prepare", "bench", "check"):
        p = sub.add_parser(c)
        p.add_argument("data_root")
        p.add_argument("runs_dir")
    p = sub.add_parser("pack")
    p.add_argument("run_dir")
    p = sub.add_parser("jobs")
    p.add_argument("runs_dir")
    for k in ("--ranks", "--cores-per-rank", "--omp", "--npme"):
        p.add_argument(k, type=int, required=True)
    p.add_argument("--time", required=True)
    p = sub.add_parser("submit")
    p.add_argument("runs_dir")
    p.add_argument("--bench", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "prepare":
            prepare(os.path.expanduser(a.data_root), a.runs_dir)
        elif a.cmd == "pack":
            pack(a.run_dir)
        elif a.cmd == "bench":
            bench(os.path.expanduser(a.data_root), a.runs_dir)
        elif a.cmd == "jobs":
            jobs(a.runs_dir, (a.ranks, a.cores_per_rank, a.omp, a.npme), a.time)
        elif a.cmd == "check":
            return 0 if check(os.path.expanduser(a.data_root), a.runs_dir) else 1
        elif a.cmd == "submit":
            submit(a.runs_dir, a.bench)
        else:
            ap.print_help()
            return 2
    except (SetupError, MC.ConfigError) as e:
        print("error: {}".format(e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
