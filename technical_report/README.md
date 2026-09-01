# Learn2Design technical report

Living LaTeX draft for the confidential 2--4 page Learn2Design submission report.
The report is a compiled narrative view; `../research_artifact/` and its raw
evidence manifest remain authoritative.

## Build

```bash
cd technical_report
make
```

The generated `main.pdf` is intentionally ignored. Use `make clean` to remove all
LaTeX build products.

## Update discipline

1. Never add a live or partially synchronized experiment to the results table.
2. Reconstruct numerical claims from frozen gate JSON, not chat or W&B summaries.
3. State topology seeds, scored duration, evidence class, and candidate direction.
4. Report rejected mechanisms with their tested scope; never universalize a small
   negative gate.
5. Replace the draft method/status paragraph only after the final submission
   candidate and clock interpretation are frozen.

Current scientific-performance cutoff: **EXP-075**; the research artifact's
terminal infrastructure cutoff is **EXP-076**, which ended before any Objective
evaluation. EXP-075 completed six fresh submission-48
versus parallel-8 pairs plus one same-state repeat. Robust primary improvement
and at least `2.185915x` throughput passed, but `+1.539675` worst harm and a
repeat sign reversal failed the frozen gate. The parallel-8 family is stopped;
no long run, scaling experiment, controller, or submission change is authorized.

## Teaching supplement

The [guided concept lab](../docs/concept-lab/) and its
[standalone narrative](../docs/concept-lab/README.md) explain the physical task,
bounded search, feasibility, Adam memory, reset fork, and evidence hierarchy. The
generated `figures/concept-*` SVG/PDF/PNG files are schematic teaching figures,
not measured UIFO landscape reconstructions.
