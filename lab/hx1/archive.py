"""Archive of labelled candidates and the deterministic stagnation controller (from the iclr27 blog harness;
scores are development merits, lower is better, None when no feasible result)."""
from dataclasses import dataclass, field

from families import FAMILIES

IMPROVE_EPS = 1e-3  # merit improvement counted as progress


@dataclass
class Archive:
    entries: list = field(default_factory=list)  # round, family, title, score, status, per_case

    def add(self, rnd, family, title, score, status, per_case=None, path=None):
        self.entries.append(dict(round=rnd, family=family, title=title, score=score, status=status,
                                 per_case=per_case or {}, path=path))

    def best(self, family=None):
        s = [e["score"] for e in self.entries if e["score"] is not None and (family is None or e["family"] == family)]
        return min(s) if s else None

    def best_entry(self, family=None):
        ok = [e for e in self.entries if e["score"] is not None and (family is None or e["family"] == family)]
        return min(ok, key=lambda e: (e["score"], e["round"])) if ok else None

    def incumbent_family(self):
        e = self.best_entry()
        return e["family"] if e else None

    def counts(self):
        c = {}
        for e in self.entries:
            c[e["family"]] = c.get(e["family"], 0) + 1
        return c

    def summary(self):
        if not self.entries:
            return "Archive: nothing tried yet."
        b = self.best()
        out = [f"Best development score so far: {b:+.4f}" if b is not None else "No feasible result yet.",
               "Method families tried (count, best score):"]
        for fam, n in sorted(self.counts().items(), key=lambda kv: -kv[1]):
            fb = self.best(fam)
            out.append(f"- {fam} ({FAMILIES.get(fam, fam).split(' (')[0]}): {n} tried, best "
                       + (f"{fb:+.4f}" if fb is not None else "none feasible"))
        out.append("Approaches tried (round, family, title -> score):")
        for e in self.entries:
            r = f"{e['score']:+.4f}" if e["score"] is not None else e["status"]
            out.append(f"- r{e['round']} [{e['family']}] {e['title'][:90]} -> {r}")
        return "\n".join(out)


@dataclass
class Controller:
    """Stagnation = no new family and no improvement of the best score for k rounds -> explore round."""
    k: int = 2
    since_progress: int = 0
    pending: str = "normal"  # normal | explore | exploit
    banned: str | None = None
    banned_last: str | None = None
    log: list = field(default_factory=list)

    def update(self, arch, rnd, family, score, mode):
        prev = arch.entries[:-1]
        prev_fams = {e["family"] for e in prev}
        prev_best = min([e["score"] for e in prev if e["score"] is not None], default=None)
        new_fam = family not in prev_fams
        improved = score is not None and (prev_best is None or score < prev_best - IMPROVE_EPS)
        fam_prev = min([e["score"] for e in prev if e["score"] is not None and e["family"] == family], default=None)
        beats_own = score is not None and (fam_prev is None or score < fam_prev - IMPROVE_EPS)
        self.since_progress = 0 if (new_fam or improved) else self.since_progress + 1
        nxt, self.banned = "normal", None
        if mode == "explore":
            self.since_progress = 0
            if beats_own and family != self.banned_last:
                nxt = "exploit"
        elif self.since_progress >= self.k:
            nxt, self.banned = "explore", arch.incumbent_family()
        self.banned_last = self.banned
        self.log.append(dict(round=rnd, mode=mode, family=family, new_family=new_fam, improved=improved,
                             beats_own=beats_own, since_progress=self.since_progress, next=nxt, banned=self.banned))
        self.pending = nxt
        return nxt
