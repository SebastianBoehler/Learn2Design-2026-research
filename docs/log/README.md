# Research log

- [`research-log-from-20261011.md`](research-log-from-20261011.md): the running log started on
  October 11 (the "fable-log"): predeclared decision rules written before the data, launches with
  job IDs, results and picks, through the final upload and the post-competition campaigns.
  Snapshot taken 2026-10-18 ~20:50 Berlin.
- [`cleanroom-spec.md`](cleanroom-spec.md): the behavioral specification the clean-room
  implementation (submissions 557 onward) was written from, without access to the source.

The live log is still appended to at `.journal/day-review-20261011/fable-log.md` (untracked)
while post-competition campaigns run. Refresh the snapshot with:

```bash
cp .journal/day-review-20261011/fable-log.md docs/log/research-log-from-20261011.md
```

When the campaigns close, replace the copy with the original and leave a symlink at the old path.
Cluster job IDs, user names and paths in the log are kept as recorded; the public export
replaces cluster user names and roots with placeholders.
