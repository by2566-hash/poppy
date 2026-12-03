"""Split a run's wall time into tool execution vs model time, from events.jsonl timestamps.
Usage: python3 timing.py <run_dir> [<run_dir> ...]"""
import json, sys
from pathlib import Path

def analyse(run):
    ev = [json.loads(l) for l in open(Path(run) / "events.jsonl") if l.strip()]
    ts = [e["timestamp"] for e in ev if "timestamp" in e]
    wall = (max(ts) - min(ts)) / 1000
    tools, steps = [], 0
    for e in ev:
        if e["type"] == "step_start":
            steps += 1
        if e["type"] == "tool_use":
            st = e["part"]["state"]; t = st.get("time") or {}
            if t.get("start") and t.get("end"):
                cmd = st.get("input", {}).get("command") or st.get("input", {}).get("filePath") or e["part"].get("tool")
                tools.append(((t["end"] - t["start"]) / 1000, e["part"].get("tool"), str(cmd).replace("\n", " ")[:90]))
    tool_s = sum(t[0] for t in tools)
    return wall, steps, len(tools), tool_s, wall - tool_s, sorted(tools, reverse=True)[:3]

for run in sys.argv[1:]:
    wall, steps, n, tool_s, model_s, top = analyse(run)
    print(f"{Path(run).name:12s} wall {wall:6.1f}s  steps {steps:2d}  tool calls {n:2d}  tool time {tool_s:6.1f}s  "
          f"model+harness {model_s:6.1f}s  model s/step {model_s/max(steps,1):5.1f}")
    for d, tool, cmd in top:
        print(f"    slowest tool {d:6.1f}s  {tool}: {cmd}")
