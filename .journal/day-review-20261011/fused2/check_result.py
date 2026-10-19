"""check_result.py RESULT_JSON [KEY=VALUE ...]: exit 0 iff the run succeeded with a finite best and every KEY equals VALUE
(string comparison). Used as a gate before dependent Slurm jobs."""
import json, math, sys

r = json.load(open(sys.argv[1]))
ok = r.get('status') == 'success' and r.get('best') is not None and math.isfinite(r['best'])
for kv in sys.argv[2:]:
    k, v = kv.split('=', 1)
    ok = ok and str(r.get(k)) == v
print('gate', 'PASS' if ok else 'FAIL', {k: r.get(k) for k in ('status', 'best', 'band', 'library')})
sys.exit(0 if ok else 1)
