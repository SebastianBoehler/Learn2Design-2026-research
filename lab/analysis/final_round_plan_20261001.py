"""Prepare and check fixed final-round planning envelopes; no scheduler actions."""
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from final_round_coverage_20261001 import OUT, ROOT, read, save, sha

BERLIN = ZoneInfo("Europe/Berlin")
WORKER_CAP = 16200
VALIDATOR_CAP = 600
MECHANICS_CAP = 1500
INFRASTRUCTURE_CAP = 240
SCORED_SECONDS = 14400


def envelope(name, methods, cases, cap_hours, finish):
    lane_seconds = MECHANICS_CAP + len(cases) * (WORKER_CAP + VALIDATOR_CAP)
    total_seconds = INFRASTRUCTURE_CAP + len(methods) * lane_seconds
    finish = datetime.fromisoformat(finish).replace(tzinfo=BERLIN)
    latest = finish - timedelta(seconds=lane_seconds)
    stages = [dict(stage="own_mechanics_and_validation", offset=0, cap=MECHANICS_CAP)]
    for i, case in enumerate(cases):
        stages.append(dict(stage=case["case"], offset=MECHANICS_CAP + i * (WORKER_CAP + VALIDATOR_CAP),
            worker_cap=WORKER_CAP, validation_cap=VALIDATOR_CAP,
            scored_seconds=SCORED_SECONDS, topology_seed=case["topology_seed"],
            optimizer_seed=case["optimizer_seed"], base_hash=case["base_hash"]))
    return dict(name=name, methods=methods, cases=[row["case"] for row in cases],
        peak_gpus=len(methods), proposed_new_cap_gpu_hours=cap_hours,
        science_gpu_hours=len(methods) * len(cases) * SCORED_SECONDS / 3600,
        frozen_maximum_allocated_gpu_seconds=total_seconds,
        frozen_maximum_allocated_gpu_hours=total_seconds / 3600,
        unassigned_cap_headroom_gpu_hours=cap_hours - total_seconds / 3600,
        per_lane_allocation_seconds=lane_seconds,
        per_lane_sbatch_time=f"{lane_seconds // 3600:02}:{lane_seconds % 3600 // 60:02}:00",
        latest_allocation_admission_berlin=latest.isoformat(),
        own_validation_finish_by_berlin=finish.isoformat(), stages=stages,
        dependency_rule="Each lane reads only its own stage validations; failure stops only own successors.",
        late_admission="Persist not-run; no shortening, retry, replacement or automatic extra allocation.")


def add_repeat_lane(option, panel):
    """Predeclare two paired seed repetitions without outcome-based selection."""
    repeated = []
    for index, method in ((0, "N"), (0, "SG"), (1, "SG"), (1, "N")):
        case = dict(panel[index], optimizer_seed=201002 + index,
                    case=panel[index]["case"] + "-" + method + "-r2", method=method)
        repeated.append(case)
    sequence = envelope("seed_replication", ["R2"], repeated, 80,
                        option["own_validation_finish_by_berlin"][:19])
    seconds = sequence["per_lane_allocation_seconds"]
    option["methods"].append("R2")
    option["peak_gpus"] += 1
    option["science_gpu_hours"] += 16
    option["frozen_maximum_allocated_gpu_seconds"] += seconds
    option["frozen_maximum_allocated_gpu_hours"] = option["frozen_maximum_allocated_gpu_seconds"] / 3600
    option["unassigned_cap_headroom_gpu_hours"] = (option["proposed_new_cap_gpu_hours"] -
                                                 option["frozen_maximum_allocated_gpu_hours"])
    own_fields = ("per_lane_allocation_seconds", "per_lane_sbatch_time",
                  "latest_allocation_admission_berlin", "own_validation_finish_by_berlin", "stages")
    option["repeat_lane"] = dict({key: sequence[key] for key in own_fields}, assignments=repeated,
        budget_scope="Shares root campaign cap; no separate cap, headroom or infrastructure allocation.",
        purpose="Two additional N/SG seed pairs on J1/J2 fixed before any outcomes; alternating method order.",
        mechanics="Own qualification covers both exact N and SG within the declared mechanics cap.")
    option["standard_lane_latest_allocation_admission_berlin"] = option["latest_allocation_admission_berlin"]
    option["latest_allocation_admission_berlin"] = min(
        option["latest_allocation_admission_berlin"], sequence["latest_allocation_admission_berlin"])
    return option


def validate(plan):
    assert plan["state"] == "reviewable_specification_not_launch_ready"
    assert not plan["authority"]["launch_authorized"]
    assert not plan["authority"]["submission_upload_authorized"]
    panel = plan["panel"]
    assert len({c["base_hash"] for c in panel}) == len(panel) == 4
    assert all(c["entry_eval_count"] == 0 for c in panel)
    for option in plan["options"]:
        count = len(option["cases"])
        expected_lane = MECHANICS_CAP + count * (WORKER_CAP + VALIDATOR_CAP)
        repeat = option.get("repeat_lane")
        standard_lanes = option["peak_gpus"] - (1 if repeat else 0)
        expected_total = INFRASTRUCTURE_CAP + standard_lanes * expected_lane
        if repeat:
            expected_total += repeat["per_lane_allocation_seconds"]
            assert repeat["per_lane_allocation_seconds"] == MECHANICS_CAP + 4 * (WORKER_CAP + VALIDATOR_CAP)
            assert "proposed_new_cap_gpu_hours" not in repeat
            repeat_latest = datetime.fromisoformat(repeat["latest_allocation_admission_berlin"])
            repeat_finish = datetime.fromisoformat(repeat["own_validation_finish_by_berlin"])
            assert (repeat_finish - repeat_latest).total_seconds() == repeat["per_lane_allocation_seconds"]
            assignments = repeat["assignments"]
            for pair in (assignments[:2], assignments[2:]):
                assert {row["method"] for row in pair} == {"N", "SG"}
                assert len({row["optimizer_seed"] for row in pair}) == 1
                assert len({row["base_hash"] for row in pair}) == 1
        assert option["per_lane_allocation_seconds"] == expected_lane
        assert option["frozen_maximum_allocated_gpu_seconds"] == expected_total
        assert expected_total <= option["proposed_new_cap_gpu_hours"] * 3600
        latest = datetime.fromisoformat(option["latest_allocation_admission_berlin"])
        finish = datetime.fromisoformat(option["own_validation_finish_by_berlin"])
        maximum_lane = max(expected_lane, repeat["per_lane_allocation_seconds"] if repeat else 0)
        assert (finish - latest).total_seconds() == maximum_lane
        science = option["stages"][1:]
        assert len(science) == count
        assert all(s["scored_seconds"] == SCORED_SECONDS for s in science)
        assert all(s["worker_cap"] == WORKER_CAP and s["validation_cap"] == VALIDATOR_CAP for s in science)
        for left, right in zip(option["stages"], option["stages"][1:]):
            cap = left.get("cap", left.get("worker_cap", 0) + left.get("validation_cap", 0))
            assert left["offset"] + cap == right["offset"]
        assert option["peak_gpus"] == len(option["methods"])
        expected_science = standard_lanes * count * 4 + (16 if repeat else 0)
        assert option["science_gpu_hours"] == expected_science
    assert plan["method_packages"]["N"]["sha256"] == sha(ROOT / plan["method_packages"]["N"]["path"])
    assert plan["method_packages"]["SG"]["status"] == "specification_only"
    assert plan["method_packages"]["B"]["status"] == "specification_only"


def main():
    contexts = read(OUT / "proposed-panel-contexts.json")
    fields = ("case", "topology_seed", "optimizer_seed", "base_hash", "n_params", "source_power_count",
              "donor_exact_topology_rows", "history_seed_overlap", "history_base_overlap", "entry_eval_count")
    panel = [{key: row[key] for key in fields} for row in contexts["cases"]]
    manifest = read(ROOT / "submissions/current/manifest.json")
    capacity = read(OUT / "capacity/receipt.json")
    methods = dict(N=dict(path=manifest["zip_path"], sha256=manifest["zip_sha256"],
                         status="immutable_submitted_reference_static_validation_only"),
                   SG=dict(status="specification_only", spec="physics-lane-spec.json"),
                   B=dict(status="specification_only", spec="optimization-lane-b-spec.json"),
                   R2=dict(status="predeclared_seed_replication_of_N_and_SG"))
    plan = dict(schema="learn2design.final-round-plan.v1",
        state="reviewable_specification_not_launch_ready", recommended_option="overnight_four_four_cases_plus_repeats",
        authority=dict(launch_authorized=False, resource_cap_approved=False,
                       cloud_inspection_authorized=False, submission_upload_authorized=False,
                       read_only_capacity_check_requested_and_completed=True,
                       old_campaign_closed=True, no_automatic_retries_or_replacements=True,
                       fourth_predeclared_replication_requested=True,
                       planning_option_selected_by_user="overnight_four_four_cases_plus_repeats",
                       planning_cap_gpu_hours_selected_by_user=80,
                       fourth_lane_condition="User October 1: include only if compute capacity supports it."),
        target=dict(ssh_alias="mlcloud-galvani", cluster="galvani", user="gfh527", account="gehler",
                    partition="a100-galvani", qos="normal", live_capacity_verified=False),
        capacity_receipt=dict(path="capacity/receipt.json", sha256=sha(OUT / "capacity/receipt.json"),
            at=capacity["at"], ordinary_state_unallocated_gpus=capacity["ordinary_state_unallocated_gpus"],
            four_lane_admission_verified=False),
        allocation=dict(gpus_per_lane=1, cpus_per_lane=4, memory_gib_per_lane=32,
                        nodes_per_lane=1, tasks_per_lane=1),
        panel=panel, panel_contexts_sha256=sha(OUT / "proposed-panel-contexts.json"),
        selection="Four draws of Random(202610010801).randrange(1, 2**31), no loss/source-count/overlap filter; no Objective evaluations.",
        scored_seconds_per_case=SCORED_SECONDS, method_packages=methods,
        options=[envelope("tonight_three_two_cases", ["N", "SG", "B"], panel[:2], 32, "2026-10-01T22:30:00"),
                 envelope("overnight_three_four_cases", ["N", "SG", "B"], panel, 64, "2026-10-02T09:00:00"),
                 add_repeat_lane(envelope("overnight_four_three_cases_plus_repeats", ["N", "SG", "B"], panel[:3], 64, "2026-10-02T09:00:00"), panel),
                 add_repeat_lane(envelope("overnight_four_four_cases_plus_repeats", ["N", "SG", "B"], panel, 80, "2026-10-02T09:00:00"), panel)],
        separate_cpu_work="Existing-data group-held-out forecasting and donor-split analysis only; no new training/resource authority.",
        readiness_requirements=["Implement SG/B and qualify declared scientific state/API contracts.",
            "Freeze exact full dependency/assets closure, package bytes, runtime policy and assignments.",
            "Implement independent per-lane bootstrap mechanics->own validation->own science succession.",
            "Pass local state/interleaving/physics and real producer-driver-validator seam tests.",
            "Obtain approval of exact frozen campaign and new cap before any cloud action.",
            "After authorization, capture live scheduler identity/capacity and qualify runtime on compute node.",
            "Do not launch any successor whose complete cap cannot fit its own finish boundary."],
        accounting="All allocated GPU time counts, including mechanics, validation and failed gates; headroom is unassigned.",
        score_contract="All planned cases retained; repeats averaged within base; equal-base mean; signed deltas/LOO as diagnostics.",
        analysis_groups=["Primary N/SG/B: shared initial seeds only on common declared bases.",
            "Repeat-only N/SG: J1/J2 shared second seeds; no B repeat imputed.",
            "Combined N/SG: within-base planned repeat averages, then equal bases; keep separate from B comparison."],
        confirmation="Keep J cases as development; predeclare separate outcome-blind confirmation and optimizer repeats before tuning.",
        final_deadline_berlin="2026-10-16T13:59:59+02:00", upstream_commit=read(OUT / "upstream/receipt.json")["commit"])
    validate(plan)
    save("campaign-plan.json", plan)
    save("plan-checks.json", dict(status="passed", plan_sha256=sha(OUT / "campaign-plan.json"),
        checked="caps, complete horizons, stage timing, distinct bases/seeds, exact N ZIP and outstanding readiness",
        objective_evaluations=0, cloud_actions=0, implemented_science_methods=["N"],
        specification_only_science_methods=["SG", "B"], launch_ready=False))
    for option in plan["options"]:
        print(option["name"], option["frozen_maximum_allocated_gpu_hours"],
              option["per_lane_sbatch_time"], option["latest_allocation_admission_berlin"])


if __name__ == "__main__":
    main()
