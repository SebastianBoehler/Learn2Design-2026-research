# Historical and runtime material

Historical experiments are evidence, not active implementation templates. Frozen
campaign sources and raw rows remain at their original `.weco/` paths so their
fingerprints and archive pointers do not change. The deterministic
`research_artifact/` snapshots make those bytes available from a clean clone.

Safe local cleanup candidates are virtual environments, JAX caches, `__pycache__`,
pytest/coverage output, root W&B runtime logs, and byte-identical duplicate working
copies of old submission directories. They are not scientific evidence and must
never be included in snapshots or commits.

Do not move or rewrite completed experiment sources merely to improve directory
appearance. New work belongs in `lab/`; historical campaigns are loaded only when
an evidence pointer requires them.
