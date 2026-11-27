"""HX3 checks on Leonardo (account aifac_p02_1675 only, debug QOS): sync code, write plans, submit one node, pull.
Transport (one SSH master connection) comes from lab/hx1/cluster.py; this module touches only l2d-hx3 jobs it
submitted itself, by job ID.

    .venv/bin/python lab/hx3/leonardo.py sync
    .venv/bin/python lab/hx3/leonardo.py submit cache          # plan name from PLANS
    .venv/bin/python lab/hx3/leonardo.py pull cache
"""
import importlib.util
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("hx1_cluster", HERE.parent / "hx1" / "cluster.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

ACCOUNT = "aifac_p02_1675"
RH, RRUNS, RCACHE = f"{C.L}/src/hx3", f"{C.L}/runs/hx3", f"{C.L}/cache/hx3"
DATA = C.F2 / "data" / "hx3-checks-20261127"
HX1_DATA = C.F2 / "data" / "hx1-20261126"
CODE = ["evaluator.py", "budget.py", "jaxcache.py", "lowfi_rank.py", "pack.sbatch", "pack_gpu.sh"]
HX1_CORE = ["evaluator.py", "context.py", "sandbox.py"]
R3 = {f"c{i}": int(l.split()[1]) for i, l in enumerate((C.F2 / "r3cases.txt").read_text().splitlines(), 1)}
CANDS = {"steered": "cands/steered-r14.py", "long": "cands/long-r12.py", "probe": "probes/compile_probe.py"}
TRAIN = f"{RH}/train-v1.json"


def ev(cand, topo, budget, cache, extra=""):
    """Plan-line tail for one evaluator run (no spaces inside arguments)."""
    return (f"evaluator.py --candidate {RH}/{CANDS[cand]} --topology-seed {R3[topo]} --budget-s {budget} "
            f"--train {TRAIN} --require-gpu" + (f" --cache-root {cache}" if cache else "") + (f" {extra}" if extra else ""))


def plan_cache():
    """B: cold (private empty root), warm (same topology, same root), cross (new topology, root holding one other
    topology), off (no cache) per GPU; four topologies per wave."""
    cold, cross = ("c1", "c2", "c3", "c4"), ("c5", "c7", "c8", "c9")
    lines = []
    for g in range(4):
        root = f"{RCACHE}/b-{{tag}}/g{g}"
        lines += [f"{g} 1 cold-{cold[g]} 1100 " + ev("probe", cold[g], 900, root),
                  f"{g} 2 warm-{cold[g]} 1100 " + ev("probe", cold[g], 900, root),
                  f"{g} 3 cross-{cross[g]} 1100 " + ev("probe", cross[g], 900, root),
                  f"{g} 4 off-{cold[g]} 1100 " + ev("probe", cold[g], 900, "")]
    return lines


PAIRS = [("steered", "c2"), ("long", "c4"), ("steered", "c4"), ("long", "c2")]


def plan_solo(budget=600):
    """A, N=1: each (candidate, topology) pair alone on one GPU, warm shared cache."""
    return [f"{g} 1 n1-{c}-{t} {budget + 600} " + ev(c, t, budget, f"{RCACHE}/shared") for g, (c, t) in enumerate(PAIRS)]


def plan_pack(budget=600, gpu3="n1"):
    """A: N=2, 4, 8 on GPUs 0-2 cycling through PAIRS; GPU 3 either N=1 (steered c2, in-job solo reference) or N=8
    under MPS (gpu3='mps8', launched with HX3_MPS_GPUS=3)."""
    lines = []
    for g, n in ((0, 2), (1, 4), (2, 8)) + (((3, 8),) if gpu3 == "mps8" else ((3, 1),)):
        tag = f"n{n}" + ("mps" if (g == 3 and gpu3 == "mps8") else "")
        for i in range(n):
            c, t = PAIRS[i % 4]
            lines.append(f"{g} 1 {tag}-{c}-{t}-s{i} {budget + 900} " + ev(c, t, budget, f"{RCACHE}/shared"))
    return lines


def plan_lowfi():
    """C: rank fidelity and per-row cost on four topologies (cold private roots, so first calls are cold)."""
    return [f"{g} 1 lowfi-{t} 1500 lowfi_rank.py --topology-seed {R3[t]} --n 192 --snaps 0,50,150 --timing-calls 10 "
            f"--cache-root {RCACHE}/c-{{tag}}/g{g}" for g, t in enumerate(("c2", "c4", "c5", "c7"))]


def plan_mps_lowfi(budget=600):
    """A under MPS at N=2 (GPU 0) and N=4 (GPU 1), same runs as plan_pack's plain N=2/N=4 (launch with
    HX3_MPS_GPUS="0 1"); C on GPUs 2 and 3, two topologies each in two waves."""
    lines = []
    for g, n in ((0, 2), (1, 4)):
        for i in range(n):
            c, t = PAIRS[i % 4]
            # cold private root: plan_pack's plain runs compiled cold too (the shared root is warm by now)
            lines.append(f"{g} 1 n{n}mps-{c}-{t}-s{i} {budget + 900} " + ev(c, t, budget, f"{RCACHE}/mps-{{tag}}/g{g}"))
    for line in plan_lowfi():
        g, w, rest = line.split(" ", 2)
        g2, wave = 2 + int(g) % 2, 1 + int(g) // 2
        lines.append(f"{g2} {wave} " + rest.replace(f"/g{g}", f"/g{g2}w{wave}"))
    return lines


def plan_det(eval_budget, ref_rate, lowfi_cost, copy_root=f"{RCACHE}/shared-copy"):
    """D: budget mode, the same candidate and seed twice: steered c2 on GPUs 0 and 1 (solo; GPU 1 reads a byte copy of
    the shared cache at another path, a cache-portability check), long c4 packed twice on GPU 2 and once solo on
    GPU 3 (determinism across packing)."""
    x = f"--eval-budget {eval_budget} --ref-rate {ref_rate} --lowfi-cost {json.dumps(lowfi_cost, separators=(',', ':'))}"
    sh = f"{RCACHE}/shared"
    return ["0 1 det-steered-c2-a 2400 " + ev("steered", "c2", 600, sh, x),
            "1 1 det-steered-c2-b 2400 " + ev("steered", "c2", 600, copy_root or sh, x),
            "2 1 det-long-c4-p0 2400 " + ev("long", "c4", 600, sh, x),
            "2 1 det-long-c4-p1 2400 " + ev("long", "c4", 600, sh, x),
            "3 1 det-long-c4-solo 2400 " + ev("long", "c4", 600, sh, x)]


def plan_det_xla(eval_budget, ref_rate, lowfi_cost):
    """D follow-up under XLA_FLAGS=--xla_gpu_deterministic_ops=true (set at submit): each candidate twice, solo."""
    x = f"--eval-budget {eval_budget} --ref-rate {ref_rate} --lowfi-cost {json.dumps(lowfi_cost, separators=(',', ':'))}"
    sh = f"{RCACHE}/shared"
    return [f"{g} 1 detx-{c}-{t}-{r} 1800 " + ev(c, t, 600, sh, x)
            for g, (c, t, r) in enumerate((("steered", "c2", "a"), ("steered", "c2", "b"), ("long", "c4", "a"),
                                           ("long", "c4", "b")))]


def sync():
    C.ssh(f"mkdir -p {RH}/hx1 {RH}/cands {RH}/probes {RRUNS}/slurm {RCACHE}")
    files = [str(HERE / f) for f in CODE] + [str(HX1_DATA / "train-v1.json")]
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", "--checksum", *files, f"{C.HOST}:{RH}/"], timeout=600)
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", "--checksum", *[str(HERE.parent / "hx1" / f) for f in HX1_CORE],
                   f"{C.HOST}:{RH}/hx1/"])
    cands = HX1_DATA / "cands" / "heldout"
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", "--checksum", str(cands / "steered-r14.py"),
                   str(cands / "long-r12.py"), f"{C.HOST}:{RH}/cands/"])
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", "--checksum", str(HERE / "probes" / "compile_probe.py"),
                   f"{C.HOST}:{RH}/probes/"])


def submit(batch, lines, minutes=30, env=""):
    tag = time.strftime("%m%d%H%M")
    DATA.mkdir(parents=True, exist_ok=True)
    plan = DATA / "plans" / f"{batch}.txt"
    plan.parent.mkdir(exist_ok=True)
    plan.write_text("\n".join(l.replace("{tag}", tag) for l in lines) + "\n")
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", str(plan), f"{C.HOST}:{RH}/plan-{batch}.txt"])
    out = C.retry(C.ssh, f"cd {RH} && {env} sbatch --parsable --account={ACCOUNT} --qos=boost_qos_dbg "
                         f"--time=00:{minutes:02d}:00 pack.sbatch {RH}/plan-{batch}.txt {RRUNS}/{batch}")
    jid = out.strip().split(";")[0]
    assert jid.isdigit(), out
    rec = dict(batch=batch, job=jid, account=ACCOUNT, qos="boost_qos_dbg", minutes=minutes, gpus=4, env=env,
               plan=str(plan.relative_to(C.ROOT)), submitted=time.strftime("%Y-%m-%d %H:%M %Z"))
    with open(DATA / "jobs.jsonl", "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    C.note(f"hx3-checks {batch}: {jid} (boost_qos_dbg, {minutes} min, {len(lines)} lines, 4 GPUs, runs/hx3/{batch}) "
           f"submitted {time.strftime('%b %d %H:%M %Z')}")
    return jid


def pull(batch):
    dst = DATA / "raw" / batch
    dst.mkdir(parents=True, exist_ok=True)
    C.retry(C.sh, ["rsync", "-e", C.RSYNC_E, "-a", f"{C.HOST}:{RRUNS}/{batch}/", f"{dst}/"], timeout=600)
    return dst


def book(jid):
    st, el = C.state(jid)
    p = DATA / "gpu_ledger.json"
    d = json.loads(p.read_text()) if p.exists() else {}
    d[jid] = round(C.gpu_hours(el, 4), 3)
    p.write_text(json.dumps(d, indent=1))
    return st, el, d[jid], sum(d.values())


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "sync":
        sync()
    elif cmd == "pull":
        print(pull(sys.argv[2]))
    elif cmd == "book":
        print(book(sys.argv[2]))
