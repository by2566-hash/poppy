"""Diagnostic only (E011 timeout investigation, 2026-11-19): does OpenCode's per-step snapshot cause the delay?

Runs a fixed 5-step micro task (no analysis question) through the REAL harness pieces:
  run_pilot.prep (fresh sandbox, APFS clone of the data, arm-D config copy, steps=50 as PILOT_STEPS=50)
  run_screen.call_model (same python, sandbox-exec wrappers, launch flags, env vars, XDG_DATA_HOME=<sb>/.ocdata)
Condition A: the sandbox's opencode.json as the harness writes it (snapshots on by default).
Condition B: the same file plus top-level "snapshot": false (OpenCode 1.18.34: Snapshot is enabled only when
             vcs == "git" and config.snapshot !== false).
Order A, B, A, B; fresh sandbox and session each time. Sandboxes: ../poppy-sandbox/E011/diag-snapshot-ab-<MMDD>/<run>/
Logs copied to ./runs/<run>/; summary in ./summary.json. Nothing in the repo's code, prompts or configs is changed.

Usage: POPPY_MODEL=openai/gpt-6-luna ~/.poppy/venv/bin/python run_ab.py
"""
import json, os, re, statistics as st, subprocess, sys, threading, time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "experiments" / "E007-pilot-prompts"))
os.environ.setdefault("POPPY_EXP", "E011-generalisation")
import run_pilot  # noqa: E402  (loads poppy/.env via common; no side effects at import)
from run_screen import call_model  # noqa: E402

ROOT_SB = run_pilot.SANDBOX / f"diag-snapshot-ab-{datetime.now():%m%d}"
OUT = HERE / "runs"
ORDER = ["A1", "B1", "A2", "B2"]
PROMPT = """This is a short diagnostic task, not an analysis. Do each numbered step as its own separate tool call, in this order, and do nothing else.
1. Write the file ./out/note.txt containing exactly this line: diagnostic run
2. Run exactly this command: python3 -c "import duckdb; r=duckdb.read_parquet('data/crashes.parquet'); print(duckdb.sql('SELECT year(crash_date) AS y, count(*) AS n FROM r GROUP BY 1 ORDER BY 1').fetchall())"
3. Run exactly this command: python3 -c "import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; plt.plot([1,2,3],[1,4,9]); plt.savefig('out/chart.png')"
4. Read the file ./out/note.txt.
5. Reply with exactly: DONE"""


class GitSampler(threading.Thread):
    """Polls ps every 0.5 s for git processes whose command line names this sandbox's snapshot store.
    Misses processes shorter than the poll interval; CPU seconds are each PID's last observed `time`."""
    def __init__(self, sb):
        super().__init__(daemon=True); self.key = str(sb / ".ocdata"); self.stop = False; self.samples = []
        self.t0 = time.time()

    def run(self):
        while not self.stop:
            out = subprocess.run(["ps", "-axo", "pid=,ppid=,%cpu=,time=,command="], capture_output=True, text=True).stdout
            for line in out.splitlines():
                if "git" in line and self.key in line:
                    pid, ppid, cpu, cput, cmd = line.split(None, 4)
                    sub = next((w for w in cmd.split() if w in ("add", "write-tree", "diff", "status", "gc", "read-tree",
                                                                "checkout-index", "ls-files", "rev-parse", "init", "config")), "?")
                    self.samples.append({"t": round(time.time() - self.t0, 2), "pid": int(pid), "ppid": int(ppid),
                                         "cpu_pct": float(cpu), "cpu_time": cput, "sub": sub})
            time.sleep(0.5)


def cpu_secs(s):  # ps time: [[dd-]hh:]mm:ss.cc
    parts = [float(x) for x in s.replace("-", ":").split(":")]
    return sum(v * 60 ** i for i, v in enumerate(reversed(parts)))


def snapshot_repo(sb):
    repos = sorted((sb / ".ocdata" / "opencode" / "snapshot").glob("*/*"))
    if not repos:
        return {"exists": False}
    g = repos[0]
    wt = subprocess.run(["git", "config", "-f", str(g / "config"), "core.worktree"], capture_output=True, text=True).stdout.strip()
    files = subprocess.run(["git", "--git-dir", str(g), "ls-files"], capture_output=True, text=True, cwd=wt or None,
                           env=dict(os.environ, GIT_OPTIONAL_LOCKS="0")).stdout.splitlines()
    rel = str(sb.resolve().relative_to(Path(wt).resolve())) + "/" if wt and str(sb.resolve()).startswith(str(Path(wt).resolve())) else None
    inside = [f for f in files if rel and f.startswith(rel)]
    return {"exists": True, "worktree": wt, "index_bytes": (g / "index").stat().st_size if (g / "index").exists() else 0,
            "indexed_total": len(files), "indexed_inside_sandbox": len(inside),
            "indexed_inside_ocdata": sum(f.startswith(rel + ".ocdata/") for f in inside) if rel else 0,
            "indexed_outside_sandbox": len(files) - len(inside),
            "store_bytes": int(subprocess.run(["du", "-sk", str(g)], capture_output=True, text=True).stdout.split()[0]) * 1024}


def analyse(sb, r, sampler):
    ev = [json.loads(l) for l in (sb / "events.jsonl").read_text().splitlines() if l.strip().startswith("{")]
    S = [e["timestamp"] for e in ev if e["type"] == "step_start"]
    F = [e["timestamp"] for e in ev if e["type"] == "step_finish"]
    gaps = [(S[i + 1] - F[i]) / 1000 for i in range(len(F)) if i + 1 < len(S)]
    tools = []
    for e in ev:
        if e["type"] == "tool_use":
            s = e["part"]["state"]; tm = s.get("time", {}); inp = s.get("input", {})
            tools.append({"tool": e["part"]["tool"], "secs": round((tm.get("end", 0) - tm.get("start", 0)) / 1000, 3),
                          "status": s.get("status"),
                          "arg": str(inp.get("command") or inp.get("filePath") or inp.get("pattern") or "")[:90]})
    snap_fields = sum(1 for e in ev if e["type"] in ("step_start", "step_finish") and e["part"].get("snapshot"))
    pids = {}
    for x in sampler.samples:
        pids[x["pid"]] = x
    note = sb / "out" / "note.txt"
    done = {"note_ok": note.exists() and note.read_text().strip() == "diagnostic run",
            "chart_ok": (sb / "out" / "chart.png").exists(),
            "duckdb_ran": any(t["tool"] == "bash" and "duckdb" in t["arg"] and t["status"] == "completed" for t in tools),
            "reply_done": r["text"].strip().endswith("DONE")}
    cfg = json.loads((sb / "opencode.json").read_text())
    return {"wall_secs": r["secs"], "secs_total": r["secs_total"], "attempts": r["attempts"], "timed_out": r["timed_out"],
            "exit": r["exit"], "errors": r["errors"], "steps": len(S), "step_finishes": len(F), "tool_calls": len(tools),
            "tool_secs_total": round(sum(t["secs"] for t in tools), 2), "tools": tools,
            "step_secs": [round((F[i] - S[i]) / 1000, 2) for i in range(len(F))],
            "gaps": [round(g, 2) for g in gaps], "gap_mean": round(st.mean(gaps), 2) if gaps else None,
            "gap_max": round(max(gaps), 2) if gaps else None,
            "task": done, "task_complete": all(done.values()),
            "config_snapshot_key": cfg.get("snapshot", "<absent>"), "events_with_snapshot_hash": snap_fields,
            "git_samples": len(sampler.samples), "git_distinct_pids": len(pids),
            "git_cpu_secs_observed": round(sum(cpu_secs(x["cpu_time"]) for x in pids.values()), 2),
            "git_max_cpu_pct": max((x["cpu_pct"] for x in sampler.samples), default=0.0),
            "git_subcommands": sorted({x["sub"] for x in sampler.samples}),
            "snapshot_repo": snapshot_repo(sb), "tokens": r["tokens"]}


def main():
    assert run_pilot.MODEL == "openai/gpt-6-luna", "set POPPY_MODEL=openai/gpt-6-luna"
    OUT.mkdir(parents=True, exist_ok=True); summary = {}
    for run in ORDER:
        sb = ROOT_SB / run
        run_pilot.prep(sb, run_pilot.CONFIG_ENUMERATE)
        cfg = json.loads((sb / "opencode.json").read_text())
        cfg["agent"]["build"]["steps"] = 50              # as PILOT_STEPS=50 in the real runs
        if run.startswith("B"):
            cfg["snapshot"] = False
        (sb / "opencode.json").write_text(json.dumps(cfg, indent=2))
        (sb / "prompt.md").write_text(PROMPT)
        sampler = GitSampler(sb); sampler.start()
        print(f"{datetime.now():%T} start {run} sb={sb}", flush=True)
        r = call_model(sb, PROMPT, timeout=run_pilot.TIMEOUT)
        sampler.stop = True; sampler.join()
        res = analyse(sb, r, sampler); summary[run] = res
        d = OUT / run; d.mkdir(exist_ok=True)
        for f in ("events.jsonl", "stderr.log", "opencode.json", "prompt.md"):
            if (sb / f).exists():
                (d / f).write_bytes((sb / f).read_bytes())
        (d / "git_samples.jsonl").write_text("".join(json.dumps(x) + "\n" for x in sampler.samples))
        (d / "result.json").write_text(json.dumps(res, indent=1))
        print(f"{datetime.now():%T} end {run}: wall={res['wall_secs']} steps={res['steps']} tools={res['tool_calls']} "
              f"complete={res['task_complete']} gap_mean={res['gap_mean']} gap_max={res['gap_max']} "
              f"git_cpu={res['git_cpu_secs_observed']} snap_hashes={res['events_with_snapshot_hash']} "
              f"repo={res['snapshot_repo'].get('exists')}", flush=True)
        (HERE / "summary.json").write_text(json.dumps({"model": run_pilot.MODEL, "sandbox_root": str(ROOT_SB),
                                                        "order": ORDER, "runs": summary}, indent=1))


if __name__ == "__main__":
    main()
