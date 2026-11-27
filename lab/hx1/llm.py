"""`claude -p` wrapper with a shared cost ledger and a hard budget stop (from the iclr27 blog harness, llm.py)."""
import fcntl, json, os, subprocess, time, uuid
from pathlib import Path

LEDGER = (Path(__file__).resolve().parents[2] / ".journal/day-review-20261011/fused2/data"
          / os.environ.get("HX1_DATA", "hx1-20261126") / "ledger.jsonl")
BUDGET_USD = float(os.environ.get("HX1_BUDGET_USD", "78"))
_SESSION_TOTAL: dict = {}  # resumed sessions report cumulative cost; store last total


def seed_session_total(session: str, tag_prefix: str):
    """After a process restart, start a resumed session's cost from the ledger's last cumulative report."""
    if LEDGER.exists():
        rows = [json.loads(l) for l in LEDGER.read_text().splitlines() if l.strip()]
        last = [r["cost_reported"] for r in rows if r["tag"].startswith(tag_prefix)]
        if last:
            _SESSION_TOTAL[session] = last[-1]
BASE = ["--disable-slash-commands", "--strict-mcp-config", "--tools", "",
        "--setting-sources", "", "--output-format", "json"]


class BudgetExceeded(RuntimeError):
    pass


def spent() -> float:
    if not LEDGER.exists():
        return 0.0
    return sum(json.loads(l)["cost"] for l in LEDGER.read_text().splitlines() if l.strip())


def _record(tag: str, cost: float, reported: float):
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with open(LEDGER, "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(json.dumps({"t": time.time(), "tag": tag, "cost": cost,
                            "cost_reported": reported}) + "\n")


def call(prompt: str, model: str, system: str, tag: str, session: str | None = None,
         resume: bool = False, retries: int = 2) -> dict:
    """One model call. session=None -> stateless; else start (resume=False) or continue it."""
    if spent() >= BUDGET_USD:
        raise BudgetExceeded(f"ledger at {spent():.2f} >= {BUDGET_USD}")
    last = None
    for attempt in range(retries + 1):
        cmd = ["claude", "-p", prompt, "--model", model, "--system-prompt", system, *BASE]
        if session is None:
            cmd.append("--no-session-persistence")
        elif resume:
            cmd += ["--resume", session]
        else:
            if attempt:  # a failed start may have left a partial session behind
                session = new_session()
            cmd += ["--session-id", session]
        # Stateless calls gain nothing from 1 h cache writes (billed at 2x input); skip caching.
        env_vars = {**os.environ, "DISABLE_PROMPT_CACHING": "1"} if session is None else None
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=1500, env=env_vars)
        try:
            env = json.loads(p.stdout)
        except json.JSONDecodeError:
            last = p.stderr[-500:] or p.stdout[-500:]
            time.sleep(10 * (attempt + 1))
            continue
        reported = float(env.get("total_cost_usd") or 0.0)
        cost = reported - _SESSION_TOTAL.get(session, 0.0) if resume else reported
        if session is not None:
            _SESSION_TOTAL[session] = reported
        _record(tag, cost, reported)
        if env.get("is_error"):
            last = str(env.get("result", ""))[:500]
            time.sleep(10 * (attempt + 1))
            continue
        return {"text": env.get("result", ""), "cost": cost, "session": session,
                "envelope": env}
    raise RuntimeError(f"claude -p failed for {tag}: {last}")


def new_session() -> str:
    return str(uuid.uuid4())
