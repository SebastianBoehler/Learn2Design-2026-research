# EXP092 lane A failure

Job2851455 failed13:46:59CEST,435s (0.120833GPUh), zero scored evaluations.
Native rank4 screen32 warmup attempted48.17GiB on A10040, caught OOM and
successfully chose its existing screen8 fallback. Corpus warmstarts completed.
Harness worker.py logged() matched any phase message containing "failed" and
raised on that recovered warmup message before the first screening result could
be logged. This is an overbroad harness gate, not failed corpus or search evidence.
The same frozen gate affects rank4 when laneB eventually reaches that method.
Do not alter running source. Preserve native fallback and distinguish fatal
corpus/mechanism failures in a future fingerprint, test this exact case.
No replacement authorized automatically. LaneB2851456 still runs control.
Raw science/observer evidence fetched and SHA256 verified; failed root retained.
Evidence run_data/exp092/exp092-top377-20260906-133831-52cb000f/.
