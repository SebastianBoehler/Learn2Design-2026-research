"""DX1 server-side debug chains (survive local SSH loss): write $ROOT/chains/<name>.sh on Leonardo and submit a chain
head that depends on `after` (afterany). Every chain job then submits exactly one successor at its start.
    .venv/bin/python lab/dx1/chain.py <name> <jobs.txt> <after_job_id> --until 2026-12-02T12:00 [--gpus 16]
Stop a chain: touch $ROOT/chains/<name>.stop (the running job finishes; no successor is submitted)."""
import argparse, sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campaign as C  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("jobs")
    ap.add_argument("after")
    ap.add_argument("--until", required=True)
    ap.add_argument("--gpus", type=int, default=16)
    a = ap.parse_args()
    k, r = C.CL["leonardo"], C.CL["leonardo"]["root"]
    until = int(datetime.fromisoformat(a.until).timestamp())
    jf = f"{r}/jobs/chain-{a.name}.txt"
    C.rsync("leonardo", [C.DATA / a.jobs], jf)
    sb = (f"sbatch --parsable --export=ALL,DX1_CHAIN={a.name} --job-name=l2d-dx1-{a.name}-auto --account={k['account']} "
          f"--partition={k['partition']} --qos=boost_qos_dbg --ntasks={a.gpus} {C.nodes_args(a.gpus, k)} --time=00:30:00 "
          f"--output={r}/runs/slurm/%x-%j.out dx1.sbatch {r} {jf}")
    script = f"""#!/bin/bash
# DX1 chain {a.name}: submit one successor of job $1 (afterany) until {a.until}, unless {r}/chains/{a.name}.stop exists
[ $(date +%s) -lt {until} ] || exit 0
[ -e {r}/chains/{a.name}.stop ] && exit 0
cd {r}/src/dx1 && id=$({sb.replace('sbatch --parsable', 'sbatch --parsable --dependency=afterany:$1')}) && echo "$(date -u +%FT%TZ) after $1 -> $id" >> {r}/chains/{a.name}.log
"""
    tmp = C.DATA / f"plan/chain-{a.name}.sh"
    tmp.write_text(script)
    C.ssh("leonardo", f"umask 077; mkdir -p {r}/chains")
    C.rsync("leonardo", [tmp], f"{r}/chains/{a.name}.sh")
    C.ssh("leonardo", f"chmod 700 {r}/chains/{a.name}.sh")
    out = C.ssh("leonardo", f"cd {r}/src/dx1 && {sb.replace('sbatch --parsable', f'sbatch --parsable --dependency=afterany:{a.after}')}").strip()
    rec = C.record()
    rec["jobs"].append(dict(cluster="leonardo", batch=f"{a.name}-head", id=out.split(';')[0], gpus=a.gpus, gpu="A100",
                            qos="boost_qos_dbg", wall="00:30:00", chain=a.name, until=a.until))
    C.JOBS.write_text(__import__("json").dumps(rec, indent=1))
    print(a.name, "head", out)


if __name__ == "__main__":
    main()
