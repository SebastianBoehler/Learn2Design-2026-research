#!/bin/bash
# DX1 chain optB: submit one successor of job $1 (afterany) until 2026-12-02T12:00, unless /leonardo_work/AIFAC_P02_1675/l2d/dx1/chains/optB.stop exists
[ $(date +%s) -lt 1796209200 ] || exit 0
[ -e /leonardo_work/AIFAC_P02_1675/l2d/dx1/chains/optB.stop ] && exit 0
cd /leonardo_work/AIFAC_P02_1675/l2d/dx1/src/dx1 && id=$(sbatch --parsable --dependency=afterany:$1 --export=ALL,DX1_CHAIN=optB --job-name=l2d-dx1-optB-auto --account=aifac_p02_1675 --partition=boost_usr_prod --qos=boost_qos_dbg --ntasks=16 --nodes=4 --ntasks-per-node=4 --gres=gpu:4 --mem=240G --time=00:30:00 --output=/leonardo_work/AIFAC_P02_1675/l2d/dx1/runs/slurm/%x-%j.out dx1.sbatch /leonardo_work/AIFAC_P02_1675/l2d/dx1 /leonardo_work/AIFAC_P02_1675/l2d/dx1/jobs/chain-optB.txt) && echo "$(date -u +%FT%TZ) after $1 -> $id" >> /leonardo_work/AIFAC_P02_1675/l2d/dx1/chains/optB.log
