#!/bin/bash
# Agent toolkit (lab/agentkit/README.md): one run on one Leonardo A100 (aifac_p02_1675 only). Same steps as lab/agentkit/galvani/job.sbatch
# (GS1-G engine trees and venv, checked by `lab run identity`). search = hx5_runner.py (CT1 global policy, racing
# module = METHOD, lib-v5; BASE = steered-r14); runner = METHOD is a full runner script taking the CT1/S2fTX flags.
# Submitted only via lab/agentkit/slurm/submit.sh with this cluster's cluster.env.
# Env from submit.sh: LAB_NAME LAB_KIND LAB_METHOD LAB_T LAB_O LAB_BUD LAB_OUT LAB_FLAGS.
#SBATCH --account=aifac_p02_1675
#SBATCH --partition=boost_usr_prod
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=60G
#SBATCH --output=/leonardo_work/AIFAC_P02_1675/l2d/lab/slurm/%x-%j.out
set -euo pipefail
umask 077
R=/leonardo_work/AIFAC_P02_1675/l2d/lab
module load python/3.11.7
V=/leonardo_work/AIFAC_P02_1675/l2d/venv/bin/python
C=$R/src/ct1 H=$R/src/hx1 X=$R/src/hx5
export XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1 PYTHONFAULTHANDLER=1
export PYTHONPATH=$R/dff/src:$R/fused2 CT1_HX1_DIR=$H HX5_CT1_DIR=$C GX1_CT1_DIR=$C
export HX5_DIAG=$X/donor-diag-table.json HX5_TRAIN=$X/train-hx5.json.gz LAB_SRC=$R/src
unset JAX_PLATFORMS JAX_COMPILATION_CACHE_DIR
mkdir -p "$LAB_OUT"
cd $R/fused2
{ date -u +%FT%TZ; hostname; echo "job $SLURM_JOB_ID cvd ${CUDA_VISIBLE_DEVICES:-} venv $V";
  nvidia-smi --query-gpu=name,uuid,driver_version,memory.total --format=csv,noheader;
  $V -c "import jax,jaxlib;print('jax',jax.__version__,jaxlib.__version__,jax.devices())" 2>&1;
  $V -m pip freeze 2>/dev/null | sha256sum;
  sha256sum $C/*.py $H/*.py $X/*.py $X/donor-diag-table.json $X/train-hx5.json.gz $R/$LAB_METHOD s2ftx.py s2ft_base.py \
    fused_runner.py fused_kernel.py assets/lib-v5.json $(ls ../libs/*.json 2>/dev/null);
  find $R/dff/src -name "*.py" | sort | xargs sha256sum | sha256sum; } > "$LAB_OUT/$LAB_NAME.probe.txt"
S2="--k-steps 32 --commit-rows 4 --eval-equivalent --library assets/lib-v5.json"
read -r -a REST <<<"${LAB_FLAGS:-}"
case $LAB_KIND in
  search) cmd=($V $X/hx5_runner.py --policy global --global-frac 0.40 --threshold -0.3 --steered $R/$LAB_METHOD
               --topology-seed $LAB_T --optimizer-seed $LAB_O --out $LAB_OUT/$LAB_NAME $S2 --budget $LAB_BUD
               "${REST[@]}") ;;  # LAB_FLAGS last: e.g. --library ../libs/lib-v6.json (outside the engine tree) overrides S2's library (LIB6)
  runner) cmd=($V $R/$LAB_METHOD --topology-seed $LAB_T --optimizer-seed $LAB_O --out $LAB_OUT/$LAB_NAME $S2
               --budget $LAB_BUD "${REST[@]}") ;;
  *) echo "bad kind $LAB_KIND" >&2; exit 2 ;;
esac
echo "cmd ${cmd[*]}" >> "$LAB_OUT/$LAB_NAME.probe.txt"
set +e
timeout --signal=ABRT --kill-after=60 $(( LAB_BUD + 2400 )) "${cmd[@]}" > "$LAB_OUT/$LAB_NAME.err" 2>&1
echo "exit $? $(date -u +%FT%TZ)" >> "$LAB_OUT/$LAB_NAME.err"
exit 0
