"""Frozen identities shared by the EXP-067 evidence audit."""

EXPERIMENT = "EXP-067-policy-hypothesis-freeze"
SOURCE_EXPERIMENT = "EXP-065-role-prior-action-labels"
SOURCE_FINGERPRINT = "32e139a817076c28667f7b741682ff6d32b0b785b27581ef7b4acc3947c64405"
TOPOLOGY_SEEDS = (173, 174, 175, 176, 177)
OPTIMIZER_SEED = 65101

ARCHIVE_RESET = "archive-reset"
ROLE_PRIOR_RESCUE = "role-prior-rescue"
ARMS = (ARCHIVE_RESET, ROLE_PRIOR_RESCUE)

PREFIX_SECONDS = 360
TAIL_SECONDS = 240
COMPLETED_STAGE_COUNT = len(TOPOLOGY_SEEDS) * (1 + len(ARMS))
PREFIX_CLOCK_EVENTS = (
    "objective_warmup",
    "start_logging",
    "scored_prefix",
    "fork_serialized",
)
TAIL_CLOCK_EVENTS = (
    "objective_warmup",
    "start_logging",
    "fork_state_loaded",
    "action_replay",
    "scored_tail",
)
