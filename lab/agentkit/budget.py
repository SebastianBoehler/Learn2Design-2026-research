"""`lab budget`: GPU-h booked in every campaign's GPU ledger (A100-h; Ferranti rows are H100-h), this toolkit's share,
jobs in flight and the caps."""
import json

from . import cluster as C
from . import paths as P
from . import runs as RU


def ledgers():
    """{ledger path: (A100-h, jobs)} for every gpu_ledger*.json under fused2/data/ (any campaign, read-only)."""
    out = {}
    for p in sorted(P.CAMPAIGN_DATA.glob("*/gpu_ledger*.json")):
        try:
            d = json.loads(p.read_text())
        except ValueError:
            continue
        rows = d.values() if isinstance(d, dict) else d
        h = sum(float(r.get("a100_h", 0) or r.get("h100_h", 0) or 0) if isinstance(r, dict) else float(r) if isinstance(r, (int, float))
                else 0.0 for r in rows)
        out[str(p.relative_to(P.CAMPAIGN_DATA))] = (round(h, 2), len(d))
    return out


def run(offline=False):
    led = ledgers()
    lab = json.loads(P.LEDGER.read_text()) if P.LEDGER.exists() else {}
    mine = (round(sum(v.get("a100_h", 0) for v in lab.values()), 2), len(lab))
    res = dict(lab_a100_h=mine[0], lab_jobs_booked=mine[1],
               all_ledgers_a100_h=round(sum(v[0] for v in led.values()), 1), ledgers=led,
               caps=dict(galvani_running_all_campaigns=P.GALVANI_CAP, lab_inflight=P.LAB_MAX,
                         leonardo_account=P.LEONARDO_ACCOUNT, confirms_per_idea=P.MAX_CONFIRMS_PER_IDEA))
    if not offline:
        st = RU.all_states(errors={})
        RU.write_ledger(st)
        running, pending, names = C.ours()
        res.update(galvani_running=running, galvani_pending=pending, lab_inflight=RU.lab_inflight(st),
                   galvani_by_prefix=_prefixes(names))
        res["lab_gpu_h_by_cluster"] = _by_cluster()
        res["lab_a100_h"] = round(sum(v["a100_h"] for v in json.loads(P.LEDGER.read_text()).values()), 2) \
            if P.LEDGER.exists() else 0.0
    return res


def _by_cluster():
    out = {}
    for cl in P.ALL_CLUSTERS:
        f = P.LEDGER if cl == "galvani" else P.DATA / f"gpu_ledger_{cl}.json"
        d = json.loads(f.read_text()) if f.exists() else {}
        out[cl] = round(sum(v.get("a100_h", 0) + v.get("h100_h", 0) for v in d.values()), 2)
    return out


def _prefixes(names):
    out = {}
    for n in names:
        k = "-".join(n.split("-")[:2])
        out[k] = out.get(k, 0) + 1
    return out


def text(r):
    lines = [f"lab A100-h booked: {r['lab_a100_h']} ({r['lab_jobs_booked']} jobs in gpu_ledger_galvani.json)"]
    if "galvani_running" in r:
        lines.append(f"Galvani (all our campaigns): running {r['galvani_running']}/{r['caps']['galvani_running_all_campaigns']}"
                     f", pending {r['galvani_pending']}; by name prefix {r['galvani_by_prefix']}")
        lines.append(f"lab jobs in flight (all clusters): {r['lab_inflight']}; Galvani lab share "
                     f"{r['caps']['lab_inflight']}; lab GPU-h by cluster {r.get('lab_gpu_h_by_cluster')} "
                     "(Ferranti = H100-h)")
    lines.append(f"Leonardo account: {r['caps']['leonardo_account']} only; confirm calls per idea: "
                 f"{r['caps']['confirms_per_idea']}")
    lines.append(f"all campaign ledgers: {r['all_ledgers_a100_h']} A100-h over {len(r['ledgers'])} files "
                 "(largest: " + ", ".join(f"{k} {v[0]}" for k, v in sorted(r["ledgers"].items(),
                                                                         key=lambda kv: -kv[1][0])[:4]) + ")")
    return "\n".join(lines)
