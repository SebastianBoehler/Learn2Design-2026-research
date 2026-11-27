"""HX2 measures for agent-written search methods (docs/research/2026-11-27-hx2-protocol.md).

(a) re-run gate and re-run noise; (b) task balance; (c) behaviour fingerprint (surviving donors, final designs,
loss-curve shape) with diversity and near-duplicates; (d) code structure (normalised AST, embedding, scaffold).
Scores are merits: lower is better. No pass/fail cutoffs are built in except where a rule is stated (re-run gate:
Pareto on confirmed per-case means; near-duplicate: closer than a re-run of the same code).
"""
import ast, itertools, json, math, urllib.request

import numpy as np

CURVE_FRACS = (0.25, 0.35, 0.5, 0.65, 0.8, 1.0)  # fractions of the budget at which the best-so-far curve is read
SCAFFOLD_CALLS = ("transplant", "resonate", "adam", "eval_z_lowfi")  # library starts, lock, S2fT's Adam, coarse grids


# ---- (a) re-run gate ------------------------------------------------------------------------------------------
def confirmed(per_case_runs):
    """per_case_runs: {case: [merit, merit, ...]} (first run and re-runs). Returns (mean over cases of the per-case
    mean, {case: mean}, re-run noise = mean absolute difference between runs of a case, None if single runs)."""
    pc = {c: float(np.mean(v)) for c, v in per_case_runs.items() if v and None not in v}
    noise = [abs(a - b) for v in per_case_runs.values() if v and None not in v for a, b in itertools.combinations(v, 2)]
    return (float(np.mean(list(pc.values()))) if pc else None), pc, (float(np.mean(noise)) if noise else None)


def gate(challenger, incumbent, tol=0.0):
    """Re-run gate with task balance: the challenger replaces the incumbent only if its confirmed mean is lower and it
    is no worse on any development case by more than tol (confirmed per-case means; tol 0 until round 10, deviation v3
    sets it to the measured re-run noise from round 11). Both are {case: [runs]}; incumbent may be None."""
    cm, cpc, _ = confirmed(challenger)
    if cm is None:
        return False, "no confirmed score"
    if incumbent is None:
        return True, "first confirmed candidate"
    im, ipc, _ = confirmed(incumbent)
    worst = max(cpc[c] - ipc[c] for c in ipc)
    if cm >= im:
        return False, f"confirmed mean {cm:+.4f} not below incumbent {im:+.4f}"
    if worst > tol:
        return False, f"single-task gain: worse by {worst:+.4f} on one case (tolerance {tol:.4f})"
    return True, f"confirmed {cm:+.4f} < {im:+.4f}, worst-case change {worst:+.4f}"


# ---- (b) task balance -----------------------------------------------------------------------------------------
def rerun_tolerance(pairs, q=95):
    """Deviation v3: the q-th percentile (numpy linear) of |first - re-run| over (method, case) development pairs."""
    d = [abs(a - b) for a, b in pairs if a is not None and b is not None]
    return float(np.percentile(d, q)), len(d)


def balance(per_case, ref):
    """Improvement over a reference per case (negative = deeper). Returns mean, worst (largest) change, the share of
    the total improvement carried by the best case, and a single-task flag (mean improves, worst case does not)."""
    d = {c: per_case[c] - ref[c] for c in ref if per_case.get(c) is not None and ref.get(c) is not None}
    if not d:
        return dict(mean=None, worst=None, top_share=None, single_task=None)
    v = np.array(list(d.values()))
    gain = -v[v < 0].sum()
    top = float(-v.min() / gain) if gain > 0 else None
    return dict(mean=float(v.mean()), worst=float(v.max()), top_share=top,
                single_task=bool(v.mean() < 0 and v.max() >= 0), per_case=d)


# ---- (c) behaviour fingerprint --------------------------------------------------------------------------------
def unit(x, lb, ub):
    x, lb, ub = (np.asarray(a, float) for a in (x, lb, ub))
    return np.clip((x - lb) / np.where(ub > lb, ub - lb, 1.0), 0.0, 1.0)


def design_distance(u1, u2):
    """RMS distance of two final designs in unit-box coordinates (0 same, about 0.4 for unrelated random designs)."""
    if u1 is None or u2 is None:
        return None
    return float(np.sqrt(np.mean((np.asarray(u1) - np.asarray(u2)) ** 2)))


def jaccard_distance(a, b):
    a, b = set(a or ()), set(b or ())
    if not a and not b:
        return None
    return 1.0 - len(a & b) / len(a | b)


def curve_shape(trace, budget):
    """Best-so-far at CURVE_FRACS of the budget, minus the final value (shape, not depth); None before the first
    feasible record. trace: [(t, best, evals), ...]."""
    tr = [(t, b) for t, b, *_ in trace or []]
    if not tr:
        return None
    vals = [min([b for t, b in tr if t <= f * budget], default=None) for f in CURVE_FRACS]
    final = vals[-1]
    return [None if v is None else v - final for v in vals] + [tr[0][0] / budget]


def curve_distance(s1, s2, missing=1.0):
    """Mean absolute difference of two curve shapes; a missing point (no feasible record yet) counts as `missing`."""
    if s1 is None or s2 is None:
        return None
    d = [missing if (a is None) != (b is None) else (0.0 if a is None else abs(a - b)) for a, b in zip(s1, s2)]
    return float(np.mean(d))


def fingerprint(res):
    """Behaviour fingerprint of one evaluation record (hx1 or hx2 evaluator JSON)."""
    lb, ub = res.get("lb"), res.get("ub")
    u = unit(res["best_x"], lb, ub).tolist() if res.get("best_x") is not None and lb is not None else None
    return dict(u=u, survivors=res.get("survivors"), curve=curve_shape(res.get("trace"), res.get("budget_s", 900)),
                best=res.get("best_at", {}).get(str(int(res.get("budget_s", 900)))) if res.get("best_at") else None)


def behaviour_distance(f1, f2):
    """Per-case components {design, donors, curve} between two fingerprints of the same case (None where missing)."""
    return dict(design=design_distance(f1["u"], f2["u"]), donors=jaccard_distance(f1["survivors"], f2["survivors"]),
                curve=curve_distance(f1["curve"], f2["curve"]))


def mean_components(fp1, fp2):
    """fp*: {case: fingerprint}. Mean over shared cases of each component."""
    out = {}
    for c in set(fp1) & set(fp2):
        for k, v in behaviour_distance(fp1[c], fp2[c]).items():
            if v is not None:
                out.setdefault(k, []).append(v)
    return {k: float(np.mean(v)) for k, v in out.items()}


def near_duplicate(d, envelope):
    """True when every available component is within the re-run envelope (max component distance between runs of the
    same code). envelope: {component: max distance}; components without an envelope are ignored."""
    ks = [k for k in d if k in envelope]
    return bool(ks) and all(d[k] <= envelope[k] for k in ks)


def diversity(fps, component="design"):
    """Mean pairwise distance of one component over candidates (fps: {name: {case: fingerprint}})."""
    ds = [mean_components(fps[a], fps[b]).get(component) for a, b in itertools.combinations(fps, 2)]
    ds = [x for x in ds if x is not None]
    return float(np.mean(ds)) if ds else None


def clusters(names, dist, envelope):
    """Single-linkage groups: two candidates join when they are near-duplicates (within the re-run envelope).
    dist(a, b) -> component dict. Returns a list of sorted name lists, largest first."""
    parent = {n: n for n in names}

    def root(n):
        while parent[n] != n:
            parent[n] = parent[parent[n]]
            n = parent[n]
        return n
    for a, b in itertools.combinations(names, 2):
        if near_duplicate(dist(a, b), envelope):
            parent[root(a)] = root(b)
    g = {}
    for n in names:
        g.setdefault(root(n), []).append(n)
    return sorted((sorted(v) for v in g.values()), key=lambda v: (-len(v), v[0]))


# ---- (d) code structure ---------------------------------------------------------------------------------------
class _Norm(ast.NodeTransformer):
    """Rename identifiers by first appearance and blank constants, keeping attribute names on ctx (the API used)."""

    def __init__(self):
        self.map = {}

    def _n(self, s):
        return self.map.setdefault(s, f"v{len(self.map)}")

    def visit_Name(self, node):
        return ast.copy_location(ast.Name(id="ctx" if node.id == "ctx" else ("np" if node.id == "np" else
                                                                             self._n(node.id)), ctx=node.ctx), node)

    def visit_arg(self, node):
        node.arg, node.annotation = ("ctx" if node.arg == "ctx" else self._n(node.arg)), None
        return node

    def visit_FunctionDef(self, node):
        node.name = node.name if node.name in ("search", "prepare") else self._n(node.name)
        node.returns = None
        self.generic_visit(node)
        if node.body and isinstance(node.body[0], ast.Expr) and isinstance(getattr(node.body[0], "value", None),
                                                                           ast.Constant):
            node.body = node.body[1:] or [ast.Pass()]
        return node

    def visit_Constant(self, node):
        return ast.copy_location(ast.Constant(value=type(node.value).__name__), node)


def ast_tokens(code):
    """Normalised AST as a token list (node types, ctx attribute names, normalised identifiers)."""
    tree = _Norm().visit(ast.parse(code))
    toks = []
    for n in ast.walk(tree):
        toks.append(type(n).__name__)
        if isinstance(n, ast.Attribute):
            toks.append("." + n.attr)
        elif isinstance(n, ast.Name):
            toks.append(n.id)
    return toks


def shingles(toks, k=5):
    return {tuple(toks[i:i + k]) for i in range(max(1, len(toks) - k + 1))}


def ast_similarity(c1, c2, k=5):
    """Jaccard similarity of k-shingles of the normalised AST walk (1 identical structure, 0 nothing shared)."""
    a, b = shingles(ast_tokens(c1), k), shingles(ast_tokens(c2), k)
    return len(a & b) / len(a | b) if a | b else 1.0


def api_calls(code):
    """Set of ctx attributes the module uses."""
    return sorted({n.attr for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Attribute)
                   and isinstance(n.value, ast.Name) and n.value.id == "ctx"})


def n_constants(code):
    """Numeric literals other than 0, 1 and -1 (tunable knobs written into the method)."""
    return sum(1 for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Constant)
               and isinstance(n.value, (int, float)) and not isinstance(n.value, bool) and n.value not in (0, 1, -1))


def halving(code):
    """Racing structure: an argsort/argpartition followed by slicing to keep a top fraction, inside a loop."""
    t = ast.parse(code)
    sort = any(isinstance(n, ast.Attribute) and n.attr in ("argsort", "argpartition") for n in ast.walk(t))
    loop = any(isinstance(n, (ast.For, ast.While)) for n in ast.walk(t))
    return sort and loop


def scaffold(code):
    """Scaffold features: which of the library/lock/Adam/coarse-grid calls are used, and a racing structure.
    'library-race' = transplants + Adam + a racing structure (the HX1 incumbent recipe)."""
    calls = set(api_calls(code))
    f = {k: any(c.startswith(k) for c in calls) for k in SCAFFOLD_CALLS}
    f["race"] = halving(code)
    f["lib_race"] = f["transplant"] and f["adam"] and f["race"]
    return f


def embed(texts, model="nomic-embed-text", url="http://localhost:11434/api/embed"):
    """Local embedding through Ollama (open model, runs on this machine). Returns an (n, d) unit-norm array."""
    req = urllib.request.Request(url, data=json.dumps(dict(model=model, input=list(texts), options=dict(num_ctx=8192),
                                                     truncate=True)).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        e = np.asarray(json.loads(r.read())["embeddings"], float)
    return e / np.linalg.norm(e, axis=1, keepdims=True)


def spearman(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 3:
        return None
    rx, ry = (np.argsort(np.argsort(a[ok])).astype(float) for a in (x, y))
    return float(np.corrcoef(rx, ry)[0, 1])


def boot_corr(x, y, n=4000, seed=20261127, method="pearson"):
    """Correlation with a bootstrap 95 % interval over items."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    if len(x) < 4:
        return None
    f = (lambda a, b: np.corrcoef(a, b)[0, 1]) if method == "pearson" else spearman
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(n):
        i = rng.integers(0, len(x), len(x))
        if np.std(x[i]) > 0 and np.std(y[i]) > 0:
            bs.append(f(x[i], y[i]))
    return dict(r=float(f(x, y)), lo=float(np.nanpercentile(bs, 2.5)), hi=float(np.nanpercentile(bs, 97.5)),
                n=int(len(x)))


def nan(v):
    return math.nan if v is None else v
