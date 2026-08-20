# Domain Docs

Before exploring, read root `CONTEXT.md` (or `CONTEXT-MAP.md` if it exists) and
any relevant `docs/adr/` files. If absent, proceed silently;
`/domain-modeling` creates them only when a real terminology or decision need
arises.

This is a single-context repository:

```
/
├── CONTEXT.md
├── docs/adr/
└── src/
```

Use the glossary vocabulary in `CONTEXT.md` when it exists. Surface any
conflict with an ADR rather than silently overriding it.
