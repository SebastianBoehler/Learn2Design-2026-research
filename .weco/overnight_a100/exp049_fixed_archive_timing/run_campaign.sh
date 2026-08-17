#!/usr/bin/env bash
set -euo pipefail

: "${EXP049_POD_ID:?set exact EXP049 pod ID}"
: "${EXP049_SSH_HOST:?set exact EXP049 SSH host}"
: "${EXP049_SSH_PORT:?set exact EXP049 SSH port}"

pod_id="$EXP049_POD_ID"
expected_rate="1.59"
expected_image="runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404"
remote_repo="/workspace/Learn2Design-2026"
campaign_rel=".weco/overnight_a100/exp049_fixed_archive_timing"
campaign_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "$campaign_dir/../../.." && pwd)"
python_bin="${L2D_PYTHON:-$repo_root/.venv/bin/python}"
key_path="/Users/sebastianboehler/.runpod/ssh/runpodctl-ssh-key"

control="fixed-reset20-archive60-adam-0.2"
candidate="fixed-reset20-archive80-adam-0.2"
tasks=(
  "126:$control" "126:$candidate"
  "127:$candidate" "127:$control"
  "128:$control" "128:$candidate"
  "129:$candidate" "129:$control"
  "130:$control" "130:$candidate"
)

pod_json="$(runpodctl pod get "$pod_id")"
test "$(jq -r '.id' <<<"$pod_json")" = "$pod_id"
test "$(jq -r '.runtimeStatus' <<<"$pod_json")" = "running"
test "$(jq -r '.gpuCount' <<<"$pod_json")" = "1"
test "$(jq -r '.costPerHr' <<<"$pod_json")" = "$expected_rate"
test "$(jq -r '.imageName' <<<"$pod_json")" = "$expected_image"
test "$(jq -r '.volumeMountPath' <<<"$pod_json")" = "/workspace"
test "$(jq -r '.ssh.ip' <<<"$pod_json")" = "$EXP049_SSH_HOST"
test "$(jq -r '.ssh.port' <<<"$pod_json")" = "$EXP049_SSH_PORT"

ssh_cmd=(ssh -i "$key_path" -p "$EXP049_SSH_PORT" -o BatchMode=yes -o StrictHostKeyChecking=accept-new "root@$EXP049_SSH_HOST")
rsync_ssh="ssh -i $key_path -p $EXP049_SSH_PORT -o BatchMode=yes -o StrictHostKeyChecking=accept-new"

"${ssh_cmd[@]}" "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | grep -Fx 'NVIDIA A100-SXM4-80GB, 81920 MiB'"
"${ssh_cmd[@]}" "test -d '$remote_repo' && mountpoint -q /workspace"
rsync -rtz --delete --exclude results --exclude __pycache__ -e "$rsync_ssh" "$campaign_dir/" "root@$EXP049_SSH_HOST:$remote_repo/$campaign_rel/"
"${ssh_cmd[@]}" "cd '$remote_repo' && PYTHONPATH='$remote_repo/$campaign_rel:$remote_repo/.weco/overnight_a100:$remote_repo' /opt/l2d-venv/bin/python -c 'import runner; print(runner.require_expected_fingerprint())'"

for index in "${!tasks[@]}"; do
  task="${tasks[$index]}"
  seed="${task%%:*}"
  arm="${task#*:}"
  user_json="$(runpodctl user)"
  balance="$(jq -r '.clientBalance' <<<"$user_json")"
  spend_rate="$(jq -r '.currentSpendPerHr' <<<"$user_json")"
  remaining=$((${#tasks[@]} - index))
  required_seconds=$((remaining * 600 + 600))
  awk -v balance="$balance" -v rate="$spend_rate" -v seconds="$required_seconds" 'BEGIN { if (balance - rate * seconds / 3600 < 4.00) exit 1 }'
  remote_result="$remote_repo/$campaign_rel/results/topology$seed/optimizer49101/arm-$arm.json"
  local_result="$campaign_dir/results/topology$seed/optimizer49101/arm-$arm.json"
  set +e
  "${ssh_cmd[@]}" "cd '$remote_repo' && L2D_PYTHON=/opt/l2d-venv/bin/python bash '$campaign_rel/run_arm.sh' --topology-seed '$seed' --optimizer-seed 49101 --seconds 600 --arm '$arm' --results-root '$remote_repo/$campaign_rel/results'"
  run_status=$?
  set -e
  "${ssh_cmd[@]}" "test -f '$remote_result'"
  remote_hash="$("${ssh_cmd[@]}" "sha256sum '$remote_result' | cut -d' ' -f1")"
  mkdir -p "$(dirname "$local_result")"
  rsync -rtz -e "$rsync_ssh" "root@$EXP049_SSH_HOST:$remote_result" "$local_result"
  local_hash="$(shasum -a 256 "$local_result" | cut -d' ' -f1)"
  test "$remote_hash" = "$local_hash"
  PYTHONPATH="$campaign_dir:$repo_root/.weco/overnight_a100:$repo_root" "$python_bin" "$campaign_dir/validate_result.py" --topology-seed "$seed" --arm "$arm" --permit-failed
  echo "EXP049_BARRIER seed=$seed arm=$arm sha256=$local_hash balance=$balance"
  if ((run_status != 0)); then
    exit "$run_status"
  fi
done

"${ssh_cmd[@]}" "cd '$remote_repo' && PYTHONPATH='$remote_repo/$campaign_rel:$remote_repo/.weco/overnight_a100:$remote_repo' /opt/l2d-venv/bin/python '$campaign_rel/summarize.py' --results-root '$remote_repo/$campaign_rel/results' >/dev/null"
PYTHONPATH="$campaign_dir:$repo_root/.weco/overnight_a100:$repo_root" "$python_bin" "$campaign_dir/summarize.py" --results-root "$campaign_dir/results" >/dev/null
remote_gate_hash="$("${ssh_cmd[@]}" "sha256sum '$remote_repo/$campaign_rel/results/gate_report.json' | cut -d' ' -f1")"
local_gate_hash="$(shasum -a 256 "$campaign_dir/results/gate_report.json" | cut -d' ' -f1)"
test "$remote_gate_hash" = "$local_gate_hash"
echo "EXP049_COMPLETE gate_sha256=$local_gate_hash"
