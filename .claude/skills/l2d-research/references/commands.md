# `lab` commands

Every command prints concise text. Pass `--json` for machine-readable output and `--author "<harness> <model>"` (or
set `LAB_AUTHOR`) to sign what you write. Both flags are accepted anywhere on the line.

| command | purpose |
|---|---|
| `lab idea new "<title>" --hypothesis ... --family F [--family G] [--parent iNNN] [--method FILE] [--kind search\|runner] [--lit L00k]` | add a node |
| `lab idea list [--status S]` / `lab idea show iNNN` / `lab idea tree` | read the lineage |
| `lab idea note iNNN "<text>"` / `lab idea close iNNN confirmed\|rejected\|abandoned --reason ...` | record lessons and decisions |
| `lab family add NAME --desc ... [--lit ...]` | extend the taxonomy |
| `lab lit add --title ... --ref URL\|arXiv --claim ... [--family F] [--idea iNNN]` / `lab lit link L00k iNNN` / `lab lit list [--idea iNNN]` | literature grounding |
| `lab run submit iNNN [--method FILE] [--stage screen\|r4\|harvest\|harvest2] [--cases a,b] [--seeds 1,2] [--budget S] [--cluster C] [--dry-run]` | queue authorized runs within cluster caps; seed overrides apply to screen |
| `lab run status [--batch B]` | states; also moves queued runs into free slots and books A100-h |
| `lab run pull [--batch B]` | fetch raw results |
| `lab run setup` / `lab run identity` | deploy and verify the remote sources |
| `lab score B [--record] [--basins]` / `lab noise` | paired score against BASE in noise units: primary horizon first (screen 1,200 s, confirm 1,800 s, r4 4 h), followed by stage-specific checkpoints and the applicable gate and label; `--at S` gives one horizon only |
| `lab basins B [--at S] [--record] [--criterion auto\|share\|route\|core\|unit]` / `lab score B --basins` / `lab basins --null` | split d into same-basin polish and valley change, against the BASE-rerun null |
| `lab confirm iNNN --reason ...` / `lab confirm iNNN --read` | holdout stage (at most 2 calls per idea; needs a screen that passes the gate; read at 1,800 s with 1,200 s and 300 s beside it) |
| `lab convergence B\|DIR` | still improving? stall time, checkpoints, curve shape |
| `lab review [--no-design]` | anti-narrowing warnings (incl. `early-polish-only`, `selection-schedule-only`) plus a DIVERGE/CHECK/DEEPEN recommendation |
| `lab explore [--design [--bounds] [--power]]` | idea-space and design-space coverage |
| `lab gap` | local curves against the leaders' official checkpoints; early official values are upper bounds |
| `lab budget [--offline]` | A100-h, jobs in flight, caps |
| `lab atlas build [--no-compute]` / `lab atlas query topologies\|basins\|bands\|timing\|chains\|cross [--case C] [--min-budget S]` / `lab atlas sql "select ..."` | loss-landscape atlas across topologies: basins, depths, visits, time to depth, frequency bands, topology regularities |
| `lab run submit ... --recorder on\|off` | evaluation recorder (default from project config); paired arms always share the setting |
