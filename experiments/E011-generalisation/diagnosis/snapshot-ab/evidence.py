"""Read-only: reproduces the numbers cited in ITERATIONS.md (2026-11-19 timeout entry).
- per-run wall time, steps, tool time and step_finish -> next step_start gaps, from events.jsonl / meta.json;
- snapshot-repo index counts (inside the run's own .ocdata vs outside the sandbox) for the envcheck sandboxes.
Usage: python3 evidence.py > evidence.txt   (run from this folder)
"""
import json, os, statistics as st, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
E011 = HERE.parents[1]
SB = E011.parents[2] / "poppy-sandbox" / "E011"
L = "D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1119"
RUNS = {
    "envcheck2 K1 (snapshots on)": E011 / "results" / f"{L}-envcheck2" / "K1-r1",
    "diag K1 (snapshots off)": HERE / "k1-nosnap",
    "formal TA01 (snapshots off)": E011 / "results" / L / "TA01-r1",
    "formal TI01 (snapshots off)": E011 / "results" / L / "TI01-r1",
}


def timing(d):
    ev = [json.loads(l) for l in (d / "events.jsonl").read_text().splitlines() if l.strip()]
    S = [e["timestamp"] for e in ev if e["type"] == "step_start"]
    F = [e["timestamp"] for e in ev if e["type"] == "step_finish"]
    gaps = [(S[i + 1] - F[i]) / 1000 for i in range(len(F)) if i + 1 < len(S)]
    tools = [(e["part"]["state"]["time"]["end"] - e["part"]["state"]["time"]["start"]) / 1000 for e in ev if e["type"] == "tool_use"]
    m = json.loads((d / "meta.json").read_text())
    return (f"secs={m['secs']} steps={m['steps']} tool_calls={m['tool_calls']} tool_secs={sum(tools):.1f} "
            f"max_tool={max(tools):.1f} gap_mean={st.mean(gaps):.2f} gap_max={max(gaps):.2f} "
            f"last3_gaps={[round(g, 1) for g in gaps[-3:]]} snapshot_hashes="
            f"{sum(1 for e in ev if e['type'] in ('step_start', 'step_finish') and e['part'].get('snapshot'))}")


def index_counts(sb):
    repos = sorted((sb / ".ocdata" / "opencode" / "snapshot").glob("*/*"))
    if not repos:
        return "no snapshot repo"
    g = repos[0]
    wt = subprocess.run(["git", "config", "-f", str(g / "config"), "core.worktree"], capture_output=True, text=True).stdout.strip()
    files = subprocess.run(["git", "--git-dir", str(g), "ls-files"], capture_output=True, text=True, cwd=wt,
                           env=dict(os.environ, GIT_OPTIONAL_LOCKS="0")).stdout.splitlines()
    rel = str(sb.resolve().relative_to(Path(wt).resolve())) + "/"
    inside = [f for f in files if f.startswith(rel)]
    return (f"worktree={'~' if wt == str(Path.home()) else wt} indexed={len(files)} inside_sandbox={len(inside)} "
            f"inside_own_.ocdata={sum(f.startswith(rel + '.ocdata/') for f in inside)} outside_sandbox={len(files) - len(inside)}")


if __name__ == "__main__":
    print("## timing")
    for name, d in RUNS.items():
        print(f"{name}: {timing(d)}")
    print("## snapshot index (snapshots-on sandboxes)")
    for tag in ("envcheck", "envcheck2", "envcheck3"):
        print(f"{tag}: {index_counts(SB / f'{L}-{tag}' / 'K1-r1')}")
    s = json.loads((HERE / "summary.json").read_text())["runs"]
    print("## micro-task A/B (summary.json)")
    for k, r in s.items():
        print(f"{k}: wall={r['wall_secs']} gap_mean={r['gap_mean']} gap_max={r['gap_max']} complete={r['task_complete']} "
              f"snapshot_hashes={r['events_with_snapshot_hash']} git_cpu_s={r['git_cpu_secs_observed']} "
              f"matplotlib_call_s={max(t['secs'] for t in r['tools'])}")
