# EXP-049 preregistration: fixed archive timing

Frozen before every paid arm.

- **Question:** Does moving the identical second archive-copy/full-Adam reset
  from 60% to 80% improve a default Adam controller?
- **Identity:** fresh topology seeds 126--130, optimizer seed 49101, 600 scored
  seconds per arm, alternating paired order.
- **Shared mechanism:** Adam 0.2; copy the global finite-feasible archive and
  fully reset Adam at 20%, then perform exactly one identical later action.
- **Treatment:** control acts at 60%; candidate acts at 80%.
- **Gate:** every identity, fingerprint, clock, base, archive, reset, state,
  post-reset, and pairing condition passes; candidate wins at least 4/5;
  median paired delta is below zero; mean paired delta is at most -0.05.
- **Scope:** rejection screen only. No dynamic trigger, third reset, generator,
  surrogate, donor, portfolio, submission edit, or Codabench upload.
- **Cost:** at most 10 paid arms, approximately $2.65 scored GPU cost, plus
  startup overhead. Preserve the hard $4 balance floor.
