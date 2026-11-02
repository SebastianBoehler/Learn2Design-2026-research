"""ZeroShot: S2fTX with no-donor start strategies (Oct 23; research only, not a submission).

Arms (fused_runner flags; protocol docs/research/2026-10-23-zero-shot-protocol.md):
  Z3 wide audition   --start-sampler physics --screen-scale 16 --natives 200
  Z1 structure prior --start-sampler structure --screen-scale 16 --natives 200
  Z4 MLSL dedup      Z3 + --dedup mlsl
  Z5 deflation       --deflate (B's start pipeline; restarts use the physics sampler)
  Z2 phase 2         --allow-own-topology (self-generated library, homotopy_runner.py)
  H2H (Nov 2)        --start-sampler resonant (PF1's resonant starts); --native-slots K reserves K of the 16 chains
                     for the best natives by audition merit and fills the rest by the library walk (mixed pools:
                     resonant natives need ~300 steps to turn feasible, so a merit-only admission after the ~90-step
                     audition never admits them)

With every knob at its default, every overridden method delegates to S2fTX unchanged, and
fused_runner instantiates plain S2fTX anyway (zero_shot_active), so default runs are bit-identical.

Wide path (sampler != uniform, screen_scale != 1, natives != 16 or dedup): the screen pool is
screen_scale * 1024 rows (uniform: S2fT's base + jitter construction scaled; physics / structure: that
many independent sampler draws), value-evaluated in blocks of 1024 until `screen_cap` of the budget is
used; `natives` diverse natives (diversity_pick, shortlist 4 x natives) then join the library rows in
zs_audition.wide_audition (natives unprotected, optional MLSL), and admission fills from the alive pool by
merit when the library walk cannot. Grad batches in the wide audition are padded to the warmed chunk so
no new batch size compiles during the run. The wide path and --deflate require the chart off.
"""
from __future__ import annotations

from collections import Counter

import numpy as np

import s2ft_base as B
import zs_samplers as S
from s2ft_base import N_CHAINS, SCREEN_BASE, SCREEN_ROWS_PER_SIGMA, SCREEN_SIGMAS, SHORTLIST
from s2ft_base import admit, bounded_to_z, build_screen_pool, diversity_pick, library_cap_order, transplant
from s2ftx import S2fTX
from zs_audition import wide_audition
from zs_deflate import DEFLATE_HEIGHT, DEFLATE_MIN_STEPS, DEFLATE_PATIENCE, DEFLATE_SIGMA, deflate_main_loop

SAMPLERS = ("uniform", "physics", "structure", "resonant")
SCREEN_BLOCK = 1024
SCREEN_CAP = 0.25

DEFAULTS = dict(start_sampler="uniform", screen_scale=1, natives=N_CHAINS, dedup=None, deflate=False,
                allow_own_topology=False, native_slots=0)


def zero_shot_active(**kw) -> bool:
    return any(kw.get(k, d) != d for k, d in DEFAULTS.items())


class ZeroShot(S2fTX):
    algorithm_str = "s2ftx_zero_shot"

    def __init__(self, start_sampler="uniform", screen_scale=1, natives=N_CHAINS, dedup=None, deflate=False,
                 allow_own_topology=False, native_slots=0, screen_cap=SCREEN_CAP, deflate_sigma=DEFLATE_SIGMA,
                 deflate_height=DEFLATE_HEIGHT, deflate_patience=DEFLATE_PATIENCE, deflate_min_steps=DEFLATE_MIN_STEPS,
                 **kw):
        super().__init__(**kw)
        if start_sampler not in SAMPLERS:
            raise ValueError(f"start_sampler must be one of {SAMPLERS}")
        if dedup not in (None, "mlsl"):
            raise ValueError("dedup must be None or 'mlsl'")
        if natives < N_CHAINS:
            raise ValueError(f"natives must be >= {N_CHAINS}")
        self.start_sampler, self.screen_scale, self.n_natives = start_sampler, int(screen_scale), int(natives)
        self.dedup, self.deflate, self.allow_own = dedup, bool(deflate), bool(allow_own_topology)
        self.native_slots = int(native_slots)
        if not 0 <= self.native_slots <= N_CHAINS:
            raise ValueError(f"native_slots must be in [0, {N_CHAINS}]")
        self.screen_cap = float(screen_cap)
        self.deflate_sigma, self.deflate_height = float(deflate_sigma), float(deflate_height)
        self.deflate_patience, self.deflate_min_steps = float(deflate_patience), int(deflate_min_steps)
        self.wide = (start_sampler != "uniform" or self.screen_scale != 1 or self.n_natives != N_CHAINS
                     or dedup is not None or self.native_slots > 0)
        if (self.deflate or self.wide) and self.chart_on:
            raise ValueError("the zero-shot wide path and --deflate need the chart off")

    def config(self) -> dict:
        return dict(start_sampler=self.start_sampler, screen_scale=self.screen_scale, natives=self.n_natives,
                    dedup=self.dedup, deflate=self.deflate, allow_own_topology=self.allow_own,
                    native_slots=self.native_slots,
                    screen_cap=self.screen_cap, wide=self.wide,
                    deflate_sigma=self.deflate_sigma if self.deflate else None,
                    deflate_height=self.deflate_height if self.deflate else None,
                    deflate_patience=self.deflate_patience if self.deflate else None,
                    deflate_min_steps=self.deflate_min_steps if self.deflate else None)

    # -- samplers ------------------------------------------------------------------
    def _to_y(self, x):
        return bounded_to_z(x, self.lb, self.ub)

    def _sample_z(self, rows: int, sampler=None):
        sampler = sampler or self.start_sampler
        if sampler == "structure":
            target = str(self.obj.problem_spec["params"]["topology"])
            x, roles = S.structure_x(self.rng, self.keys, self.lb, self.ub, rows, target)
            self.stats.setdefault("structure_roles", roles)
        elif sampler == "resonant":
            x = S.resonant_x(self.rng, self.keys, self.lb, self.ub, rows)
        else:
            x = S.physics_x(self.rng, self.keys, self.lb, self.ub, rows)
        return self._to_y(x)

    def _restart_z(self):
        return self._sample_z(1, self.start_sampler if self.start_sampler in ("structure", "resonant") else "physics")[0]

    # -- hooks -----------------------------------------------------------------------
    def _kick_pool(self, library, target, orbit):
        return super()._kick_pool(library, target, set() if self.allow_own else orbit)

    def _initialize_chains_x(self, library, orbit):
        if self.allow_own:
            orbit = set()
        if not self.wide:
            return super()._initialize_chains_x(library, orbit)
        return self._wide_init(library, orbit)

    def _main_loop(self, z, audition_merits):
        if not self.deflate:
            return super()._main_loop(z, audition_merits)
        return deflate_main_loop(self, z, audition_merits)

    # -- wide path -------------------------------------------------------------------
    def _grad_padded(self, z):
        n, cs = len(z), self.cs
        pad = (-n) % cs
        zz = np.concatenate([z, np.repeat(z[-1:], pad, axis=0)]) if pad else z
        loss, mer, grad = self._grad_eval(zz)
        return mer[:n], grad[:n]

    def _screen_pool(self):
        s = self.screen_scale
        if self.start_sampler == "uniform":
            return build_screen_pool(self._uniform_z(SCREEN_BASE * s), self.rng, SCREEN_SIGMAS, SCREEN_ROWS_PER_SIGMA * s)
        return self._sample_z(s * (SCREEN_BASE + len(SCREEN_SIGMAS) * SCREEN_ROWS_PER_SIGMA))

    def _wide_init(self, library, orbit):
        obj, t0 = self.obj, self.obj.time_elapsed
        lib = [e for e in library if e["topology"] not in orbit]
        z_lib = np.array([self._to_y(transplant(e["kv"], self.keys, self.lb, self.ub)) for e in lib]) \
            if lib else np.zeros((0, self.n))
        if len(lib) > self.library_cap:
            keep = library_cap_order([e["prior"] for e in lib], self._value_eval(z_lib), self.library_cap)
            lib, z_lib = [lib[i] for i in keep], z_lib[keep]
        pool = self._screen_pool()
        merits = []
        for a in range(0, len(pool), SCREEN_BLOCK):
            if a and (obj.budget_exceeded or obj.budget_progress_fraction >= self.screen_cap):
                break
            merits.append(self._value_eval(pool[a:a + SCREEN_BLOCK]))
        merits = np.concatenate(merits)
        pool = pool[:len(merits)]
        k = min(self.n_natives, len(pool))
        pick = diversity_pick(pool, merits, self.ub - self.lb, max(SHORTLIST, 4 * k), k)
        natives, nat_merits = pool[pick], merits[pick]
        st = self.stats
        st.update(screen_rows=int(len(pool)), screen_best=float(merits.min()), natives=int(k),
                  screen_feasible=int(np.sum(merits < B.MERIT_OFFSET)), screen_seconds=float(obj.time_elapsed - t0))
        self._log(f"wide screen ({self.start_sampler}): {len(pool)} rows, best merit {merits.min():.4f}, "
                  f"feasible {st['screen_feasible']}, natives {k}, {st['screen_seconds']:.0f}s")
        cand = np.concatenate([natives, z_lib])
        cand_m = np.concatenate([nat_merits, np.full(len(lib), np.inf)])
        priors = [None] * k + [e["prior"] for e in lib]
        topologies = [None] * k + [e["topology"] for e in lib]
        is_library = [False] * k + [True] * len(lib)

        def should_stop():
            return obj.budget_exceeded or obj.time_elapsed - t0 > B.AUDITION_CAP_S

        aud = wide_audition(cand, cand_m, self._grad_padded, should_stop, self.rungs, self.dedup, N_CHAINS)
        st.update(audition_sizes=aud["sizes"], audition_completed=aud["completed"], audition_steps=aud["steps"],
                  dedup_r0=aud["dedup_r0"], dedup_radii=aud["dedup_radii"], dedup_removed=aud["dedup_removed"])
        if aud["completed"] == 0:
            order = np.argsort(aud["best"][:k], kind="stable")[:N_CHAINS]
            self._note("info", f"wide audition completed no rung ({aud['steps']} steps); best natives kept")
            return aud["best_z"][order], aud["best"][order]
        chosen = admit(aud["best"], priors, topologies, is_library, aud["alive"], N_CHAINS - self.native_slots)
        if self.native_slots:  # --native-slots: the best natives by audition merit take the reserved slots
            nat = [i for i in np.argsort(aud["best"][:k], kind="stable") if i not in chosen][:self.native_slots]
            chosen = sorted(chosen + [int(i) for i in nat], key=lambda i: aud["best"][i])
        if len(chosen) < N_CHAINS:  # tiny pool: fill with the best remaining candidates
            rest = [int(i) for i in np.argsort(aud["best"], kind="stable") if i not in chosen]
            chosen = sorted(chosen + rest[:N_CHAINS - len(chosen)], key=lambda i: aud["best"][i])
        st["admitted_library"] = int(sum(is_library[i] for i in chosen))
        st["admitted_topologies"] = dict(Counter(topologies[i] or "native" for i in chosen))
        self._log(f"admission (wide): {st['admitted_library']} from library, natives {k}, rungs {aud['completed']}, "
                  f"steps {aud['steps']}, alive sizes {aud['sizes']}, dedup removed {aud['dedup_removed']}, "
                  f"{obj.time_elapsed - t0:.0f}s, best merit {aud['best'][chosen[0]]:.4f}")
        return aud["best_z"][chosen], aud["best"][chosen]
