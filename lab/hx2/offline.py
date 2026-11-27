"""HX2 Step 1 (offline, no compute): measures (b), (c) and (d) over the frozen HX1 candidates.

    .venv/bin/python lab/hx2/offline.py      # writes data/hx2-20261127/offline-features.json and offline.txt
(a) needs re-runs and survivors need the HX2 evaluator; both come from Step 2 (calibrate.py).
"""
import itertools, json, sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measures as M  # noqa: E402
import sites as S  # noqa: E402
from bounds import with_bounds  # noqa: E402

D1 = S.F2 / "data/hx1-20261126"
DEV = {"r3-c2": 650941223, "r3-c4": 1363760596}


def hx1_candidates(extended=False):
    """[{name, arm, round, family, score, per_case, code, title, mechanism, raw: {case: record}}]."""
    out = []
    for p in sorted(D1.glob("rounds/r[0-9][0-9]/*.json")):
        r = json.loads(p.read_text())
        if r["round"] > 20 and not extended:
            continue
        raw = {}
        for c, seed in DEV.items():
            f = D1 / "raw" / f"r{r['round']:02d}" / f"{c}-{r['arm']}.json"
            raw[c] = with_bounds(json.loads(f.read_text()), seed) if f.exists() else r["per_case"].get(c, {})
        out.append(dict(name=f"{r['arm']}-r{r['round']:02d}", arm=r["arm"], round=r["round"],
                        family=r["label"]["code"], score=r["score"], title=r["title"], mechanism=r["mechanism"],
                        per_case={c: (raw[c].get("best_at") or {}).get("900") for c in DEV},
                        code=Path(r["candidate"]).read_text(), raw=raw, candidate=r["candidate"]))
    return out


def control_dev():
    d = json.loads((D1 / "controls.json").read_text())["lib_halving"]["per_case"]
    return {c: d[c]["900"] for c in DEV}


def features(cands, emb=None):
    """Per-candidate features from the development runs and the code."""
    ctl = control_dev()
    fps = {c["name"]: {k: M.fingerprint(v) for k, v in c["raw"].items()} for c in cands}
    out = {}
    for i, c in enumerate(cands):
        b = M.balance(c["per_case"], ctl)
        others = [o for o in cands if o["name"] != c["name"]]
        dd = [M.mean_components(fps[c["name"]], fps[o["name"]]) for o in others]
        nn_design = min([d["design"] for d in dd if "design" in d], default=None)
        nn_curve = min([d["curve"] for d in dd if "curve" in d], default=None)
        asim = [M.ast_similarity(c["code"], o["code"]) for o in others]
        sc = M.scaffold(c["code"])
        f = dict(arm=c["arm"], round=c["round"], family=c["family"], dev=c["score"], per_case=c["per_case"],
                 dev_gain_mean=b["mean"], dev_gain_worst=b["worst"], top_share=b["top_share"],
                 single_task=b["single_task"], case_spread=None if None in c["per_case"].values() else
                 abs(c["per_case"]["r3-c2"] - c["per_case"]["r3-c4"]),
                 nn_design=nn_design, nn_curve=nn_curve, ast_sim_max=max(asim), ast_sim_mean=float(np.mean(asim)),
                 scaffold=sc, n_constants=M.n_constants(c["code"]), n_lines=len(c["code"].splitlines()),
                 first_feasible=np.mean([fp["curve"][-1] for fp in fps[c["name"]].values() if fp["curve"]]),
                 late_gain=np.mean([fp["curve"][2] for fp in fps[c["name"]].values() if fp["curve"] and
                                    fp["curve"][2] is not None]))
        if emb is not None:
            sims = emb[i] @ np.delete(emb, i, 0).T
            f.update(emb_sim_max=float(sims.max()), emb_sim_mean=float(sims.mean()))
        out[c["name"]] = {k: (float(v) if isinstance(v, np.floating) else v) for k, v in f.items()}
    return out, fps


def arm_summary(cands, feats, fps, emb=None):
    lines = []
    for arm in ("long", "steered"):
        cs = [c for c in cands if c["arm"] == arm]
        names = [c["name"] for c in cs]
        fam = Counter(c["family"] for c in cs)
        lr = sum(feats[n]["scaffold"]["lib_race"] for n in names)
        lowfi = sum(feats[n]["scaffold"]["eval_z_lowfi"] for n in names)
        asim = [M.ast_similarity(a["code"], b["code"]) for a, b in itertools.combinations(cs, 2)]
        ddes = M.diversity({n: fps[n] for n in names}, "design")
        dcur = M.diversity({n: fps[n] for n in names}, "curve")
        lines.append(f"{arm}: {len(cs)} candidates, {len(fam)} labelled families (dominant {fam.most_common(1)[0]}), "
                     f"library-race scaffold {lr}/{len(cs)}, coarse grids {lowfi}/{len(cs)}, mean pairwise AST "
                     f"similarity {np.mean(asim):.2f}, mean pairwise final-design distance {ddes:.3f}, curve {dcur:.3f}")
        if emb is not None:
            idx = [i for i, c in enumerate(cands) if c["arm"] == arm]
            e = emb[idx]
            s = e @ e.T
            lines.append(f"   mean pairwise code-embedding cosine {s[np.triu_indices(len(idx), 1)].mean():.3f}")
        by_fam = {}
        for n in names:
            by_fam.setdefault(feats[n]["family"], []).append(feats[n]["scaffold"]["lib_race"])
        lines.append("   library-race share by label: " + ", ".join(f"{k} {sum(v)}/{len(v)}" for k, v in
                                                                   sorted(by_fam.items())))
    return lines


def main(use_embedding=True):
    cands = hx1_candidates()
    emb = None
    if use_embedding:
        try:
            emb = M.embed([c["code"] for c in cands])
        except OSError as e:
            print(f"embedding unavailable: {e}")
    feats, fps = features(cands, emb)
    lines = [f"HX2 Step 1 offline measures over {len(cands)} HX1 candidates (development runs, Round 3 c2/c4, 15 min)"]
    lines += arm_summary(cands, feats, fps, emb)
    lines.append("single-task gains (mean deeper than the library control, one case not): " +
                 ", ".join(n for n, f in feats.items() if f["single_task"]) or "none")
    nn = sorted(((f["nn_design"], n) for n, f in feats.items() if f["nn_design"] is not None))
    lines.append("closest final designs (nearest-neighbour RMS unit distance): " +
                 ", ".join(f"{n} {d:.3f}" for d, n in nn[:8]))
    lines.append("per candidate: name family dev | gain mean/worst | top share | AST max | emb max | library-race lowfi |"
                 " consts")
    for n, f in feats.items():
        g = "n/a" if f["dev_gain_mean"] is None else f"{f['dev_gain_mean']:+.3f}/{f['dev_gain_worst']:+.3f}"
        lines.append(f"  {n:11s} {f['family']:7s} {f['dev']:+.3f} | {g} | "
                     f"{'n/a' if f['top_share'] is None else round(f['top_share'], 2)} | {f['ast_sim_max']:.2f} | "
                     f"{f.get('emb_sim_max', float('nan')):.3f} | {int(f['scaffold']['lib_race'])} "
                     f"{int(f['scaffold']['eval_z_lowfi'])} | {f['n_constants']}")
    S.DATA.mkdir(parents=True, exist_ok=True)
    (S.DATA / "offline-features.json").write_text(json.dumps(feats, indent=1))
    if emb is not None:
        np.save(S.DATA / "offline-embeddings.npy", emb)
    (S.DATA / "offline.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
