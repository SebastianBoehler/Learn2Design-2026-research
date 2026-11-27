#!/bin/bash
# HX3 GPU packing: run one GPU's share of a plan inside one Slurm step (1 GPU, its CPUs). Lines for this GPU are
# grouped by wave; a wave's N processes run concurrently on the GPU, waves run one after another.
# Usage: pack_gpu.sh GPU PLAN OUT_DIR
#   PLAN lines: gpu wave name kill_s script args...   (script relative to $H; --out $OUT_DIR/name.json is appended)
# Env: H (hx3 dir), HX3_MPS=1 (all GPUs) or HX3_MPS_GPUS="3" (listed GPUs) to start a per-step CUDA MPS daemon
#      when the binary exists,
#      HX3_MEM_TOTAL (fraction of GPU memory shared by a wave, default 0.9).
set -uo pipefail
g=$1; plan=$2; O=$3
mkdir -p "$O"
probe=$O/gpu$g.probe.txt
{ date -u +%FT%TZ; hostname; echo "job ${SLURM_JOB_ID:-} step ${SLURM_STEP_ID:-} cvd ${CUDA_VISIBLE_DEVICES:-}";
  echo "cpus $(nproc)"; nvidia-smi --query-gpu=name,uuid,driver_version,memory.total,compute_mode --format=csv,noheader;
  echo "mps_bin $(command -v nvidia-cuda-mps-control || echo none)"; } > "$probe" 2>&1
nvidia-smi --query-gpu=timestamp,utilization.gpu,utilization.memory,memory.used,power.draw,clocks.sm \
  --format=csv,noheader,nounits -lms 2000 > "$O/gpu$g.smi.csv" 2>/dev/null &
smi=$!
( while true; do echo "# $(date -u +%T)"; nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits;
  sleep 10; done ) > "$O/gpu$g.apps.txt" 2>/dev/null &
apps=$!
mps=0
case " ${HX3_MPS_GPUS:-} " in *" $g "*) HX3_MPS=1 ;; esac
if [ "${HX3_MPS:-0}" = 1 ] && command -v nvidia-cuda-mps-control >/dev/null; then
  export CUDA_MPS_PIPE_DIRECTORY=/tmp/hx3-mps-${SLURM_JOB_ID:-0}-$g CUDA_MPS_LOG_DIRECTORY=/tmp/hx3-mpslog-${SLURM_JOB_ID:-0}-$g
  mkdir -p "$CUDA_MPS_PIPE_DIRECTORY" "$CUDA_MPS_LOG_DIRECTORY"
  nvidia-cuda-mps-control -d && mps=1
fi
echo "mps $mps" >> "$probe"
export HX3_MPS=$mps
for wave in $(awk -v g="$g" '$1 == g {print $2}' "$plan" | sort -n | uniq); do
  n=$(awk -v g="$g" -v w="$wave" '$1 == g && $2 == w' "$plan" | wc -l | tr -d ' ')
  frac=$(awk -v n="$n" -v t="${HX3_MEM_TOTAL:-0.9}" 'BEGIN {f = t / n; if (f > 0.9) f = 0.9; printf "%.3f", f}')
  echo "wave $wave n $n mem_fraction $frac start $(date -u +%T)" >> "$probe"
  slot=0; pids=()
  while read -r gg ww name kill script rest; do
    [ "$gg" = "$g" ] && [ "$ww" = "$wave" ] || continue
    # shellcheck disable=SC2086  # rest is a plain word list (no spaces inside arguments)
    HX3_PACK_N=$n HX3_PACK_SLOT=$slot XLA_PYTHON_CLIENT_PREALLOCATE=false XLA_PYTHON_CLIENT_MEM_FRACTION=$frac \
      timeout --signal=KILL "$kill" python "$H/$script" $rest --out "$O/$name.json" > "$O/$name.err" 2>&1 &
    pids+=($!); slot=$((slot + 1))
  done < "$plan"
  [ ${#pids[@]} -gt 0 ] && wait "${pids[@]}"
  echo "wave $wave end $(date -u +%T)" >> "$probe"
done
[ "$mps" = 1 ] && echo quit | nvidia-cuda-mps-control
kill "$smi" "$apps" 2>/dev/null
exit 0
