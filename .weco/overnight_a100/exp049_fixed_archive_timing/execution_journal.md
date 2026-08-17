# EXP-049 execution journal

Raw JSON is authoritative. This journal is initialized before launch. The final
source fingerprint, live account gate, exact pod identity, per-arm hashes, gate
result, stop state, and settled balance will be appended as execution proceeds.

## Frozen identity

- Source fingerprint: `df1846ebb2ff0a5adfa4796a94351100eb2437b8da546767b2dd1791729ae1e1`
- Topology seeds: `126--130`
- Optimizer seed: `49101`
- Budget: `600` scored seconds per arm
- Order: `126 C/T80`, `127 T80/C`, `128 C/T80`, `129 T80/C`, `130 C/T80`
- Gate: candidate wins at least `4/5`, median delta below zero, mean delta at
  most `-0.05`, with every evidence invariant valid.
