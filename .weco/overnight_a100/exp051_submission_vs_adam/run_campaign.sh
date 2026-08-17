#!/usr/bin/env bash
set -euo pipefail

pod_id="jdx5ok3o83hwpl"
expected_rate="1.59"
expected_image="runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404"
remote_repo="/workspace/Learn2Design-2026"
campaign_rel=".weco/overnight_a100/exp051_submission_vs_adam"
candidate_rel=".weco/overnight_a100/submission_candidate_archive20_archive60"
campaign_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "$campaign_dir/../../.." && pwd)"
python_bin="${L2D_PYTHON:-$repo_root/.venv/bin/python}"
key_path="/Users/sebastianboehler/.runpod/ssh/runpodctl-ssh-key"
optimizer_seed="51101"

control="plain-strict-clock-adam-0.2"
candidate="submission-archive20-archive60-adam-0.2"
tasks=()
for seed in {137..146}; do
  if (( seed % 2 == 1 )); then
    tasks+=("$seed:$control" "$seed:$candidate")
  else
    tasks+=("$seed:$candidate" "$seed:$control")
  fi
done

automation="/Users/sebastianboehler/.codex/automations/keep-exp-046-runpod-available/automation.toml"
grep -Fq 'status = "ACTIVE"' "$automation"
grep -Fq "$pod_id" "$automation"
grep -Fq '2026-08-18T05:30:00Z' "$automation"

pod_json="$(runpodctl pod get "$pod_id")"
test "$(jq -r '.id' <<<"$pod_json")" = "$pod_id"
test "$(jq -r '.runtimeStatus' <<<"$pod_json")" = "running"
test "$(jq -r '.gpuCount' <<<"$pod_json")" = "1"
test "$(jq -r '.costPerHr' <<<"$pod_json")" = "$expected_rate"
test "$(jq -r '.imageName' <<<"$pod_json")" = "$expected_image"
test "$(jq -r '.volumeMountPath' <<<"$pod_json")" = "/workspace"
host="$(jq -r '.ssh.ip' <<<"$pod_json")"
port="$(jq -r '.ssh.port' <<<"$pod_json")"
ssh_cmd=(ssh -i "$key_path" -p "$port" -o BatchMode=yes -o StrictHostKeyChecking=accept-new "root@$host")
rsync_ssh="ssh -i $key_path -p $port -o BatchMode=yes -o StrictHostKeyChecking=accept-new"
wandb_exports="export WANDB_API_KEY=\"\$(tr '\\0' '\\n' </proc/1/environ | sed -n 's/^WANDB_API_KEY=//p')\"; export WANDB_PROJECT=\"\$(tr '\\0' '\\n' </proc/1/environ | sed -n 's/^WANDB_PROJECT=//p')\""

"${ssh_cmd[@]}" "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | grep -Fx 'NVIDIA A100-SXM4-80GB, 81920 MiB'"
"${ssh_cmd[@]}" "mountpoint -q /workspace && findmnt -no SOURCE /workspace | grep -Fq 'z4dv28i980'"
rsync -rtz --delete --exclude results --exclude __pycache__ -e "$rsync_ssh" "$campaign_dir/" "root@$host:$remote_repo/$campaign_rel/"
rsync -rtz --delete --exclude __pycache__ -e "$rsync_ssh" "$repo_root/$candidate_rel/" "root@$host:$remote_repo/$candidate_rel/"
"${ssh_cmd[@]}" "cd '$remote_repo' && PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH='$remote_repo/$campaign_rel:$remote_repo' /opt/l2d-venv/bin/python -m pytest -o addopts='' -q '$campaign_rel/test_campaign.py'"
"${ssh_cmd[@]}" "cd '$remote_repo' && PYTHONPATH='$remote_repo/$campaign_rel:$remote_repo' /opt/l2d-venv/bin/python -c 'import runner; print(runner.require_expected_fingerprint())'"
wandb_available=true
if ! "${ssh_cmd[@]}" "$wandb_exports; test -n \"\$WANDB_API_KEY\"; cd '$remote_repo' && WANDB_SILENT=true timeout 60s /opt/l2d-venv/bin/python -c \"import wandb; r=wandb.init(project='learn2design-2026',group='EXP-051-submission-vs-adam',job_type='preflight',name='exp051-preflight',settings=wandb.Settings(silent=True)); r.log({'preflight':1}); print(r.id); r.finish()\""; then
  wandb_available=false
  echo "EXP051_WANDB_ERROR preflight_failed_or_timed_out raw_json_remains_authoritative"
fi

for index in "${!tasks[@]}"; do
  task="${tasks[$index]}"
  seed="${task%%:*}"
  arm="${task#*:}"
  user_json="$(runpodctl user)"
  balance="$(jq -r '.clientBalance' <<<"$user_json")"
  spend_rate="$(jq -r '.currentSpendPerHr // 1.623' <<<"$user_json")"
  remaining=$(( ${#tasks[@]} - index ))
  required_seconds=$(( remaining * 1200 + 1800 ))
  awk -v balance="$balance" -v rate="$spend_rate" -v seconds="$required_seconds" 'BEGIN { if (balance - rate * seconds / 3600 < 4.00) exit 1 }'

  remote_result="$remote_repo/$campaign_rel/results/topology$seed/optimizer$optimizer_seed/arm-$arm.json"
  local_result="$campaign_dir/results/topology$seed/optimizer$optimizer_seed/arm-$arm.json"
  "${ssh_cmd[@]}" "cd '$remote_repo' && L2D_PYTHON=/opt/l2d-venv/bin/python bash '$campaign_rel/run_arm.sh' --topology-seed '$seed' --optimizer-seed '$optimizer_seed' --seconds 1200 --arm '$arm'"
  remote_hash="$("${ssh_cmd[@]}" "sha256sum '$remote_result' | cut -d' ' -f1")"
  mkdir -p "$(dirname "$local_result")"
  rsync -rtz -e "$rsync_ssh" "root@$host:$remote_result" "$local_result"
  local_hash="$(shasum -a 256 "$local_result" | cut -d' ' -f1)"
  test "$remote_hash" = "$local_hash"
  PYTHONPATH="$campaign_dir:$repo_root" "$python_bin" -c "import json; r=json.load(open('$local_result')); assert r['status']=='success'; assert r['campaign_source_fingerprint']==open('$campaign_dir/expected_source.sha256').read().strip()"
  wandb_id="not_published"
  if [[ "$wandb_available" = true ]]; then
    if wandb_output="$("${ssh_cmd[@]}" "$wandb_exports; test -n \"\$WANDB_API_KEY\"; cd '$remote_repo' && WANDB_SILENT=true PYTHONPATH='$remote_repo/$campaign_rel:$remote_repo' timeout 60s /opt/l2d-venv/bin/python '$campaign_rel/wandb_publish.py' '$remote_result'")"; then
      wandb_id="$(tail -n 1 <<<"$wandb_output")"
    else
      wandb_available=false
      wandb_id="publish_failed"
      echo "EXP051_WANDB_ERROR arm_publish_failed seed=$seed arm=$arm raw_json_preserved"
    fi
  fi
  echo "EXP051_BARRIER pair=$((index / 2 + 1)) seed=$seed arm=$arm loss=$(jq -r '.best_feasible_loss' "$local_result") wandb=$wandb_id sha256=$local_hash balance=$balance"
done

"${ssh_cmd[@]}" "cd '$remote_repo' && PYTHONPATH='$remote_repo/$campaign_rel:$remote_repo' /opt/l2d-venv/bin/python '$campaign_rel/summarize.py' >/dev/null"
PYTHONPATH="$campaign_dir:$repo_root" "$python_bin" "$campaign_dir/summarize.py" >/dev/null
remote_gate="$remote_repo/$campaign_rel/results/gate_report.json"
remote_hash="$("${ssh_cmd[@]}" "sha256sum '$remote_gate' | cut -d' ' -f1")"
local_hash="$(shasum -a 256 "$campaign_dir/results/gate_report.json" | cut -d' ' -f1)"
test "$remote_hash" = "$local_hash"
echo "EXP051_COMPLETE gate_sha256=$local_hash"
runpodctl pod stop "$pod_id"
runpodctl pod get "$pod_id" | jq -e '.id == "jdx5ok3o83hwpl" and .runtimeStatus != "running"' >/dev/null
echo "EXP051_STOPPED pod=$pod_id"
