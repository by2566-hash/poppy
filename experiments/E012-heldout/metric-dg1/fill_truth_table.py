"""Fill the "Reference result (gold)" column of TRUTH_TABLE.draft.md from the merged E012 gold only (no run output exists),
mechanically, and write TRUTH_TABLE.md (PROTOCOL.md F4b). The reference helps a labeller find the comparison; it never
marks a statement right or wrong (RULE.md §6). Rule, per reading:
  key_kind year  -> each column: value in the first and last year (2013 -> 2025) and the direction (up / down / flat, ±2%)
  other key kinds -> pooled column sums over the rows for count columns ("_before"/"_after" pairs side by side), or the
                     first rows as given (ranked tables such as top ZIPs)
usage: python3 experiments/E012-heldout/metric-dg1/fill_truth_table.py"""
import json
from pathlib import Path
H = Path(__file__).resolve().parent
G = json.loads((H.parents[1] / "E007-pilot-prompts" / "gold_readings.json").read_text())


def fmt(v):
    if v is None: return "–"
    return f"{v:,.0f}" if abs(v) >= 100 or float(v).is_integer() else f"{v:.2f}"


def direction(a, b):
    if a is None or b is None: return "?"
    if a == 0: return "up" if b > 0 else "flat"
    r = (b - a) / abs(a)
    return "up" if r > .02 else "down" if r < -.02 else "flat"


def summarise(name, r):
    cols, rows = r["columns"], r["rows"]
    if r["key_kind"] == "year":
        first, last = rows[0], rows[-1]
        parts = [f"{c} {fmt(first[i + 1])} → {fmt(last[i + 1])} ({direction(first[i + 1], last[i + 1])})" for i, c in enumerate(cols)]
        return f"*{name}* ({first[0]} → {last[0]}): " + "; ".join(parts)
    if r["key_kind"] == "hour":
        sums = {c: sum(row[i + 1] or 0 for row in rows) for i, c in enumerate(cols)}
        return f"*{name}* (pooled over {len(rows)} hours): " + "; ".join(f"{c} {fmt(v)}" for c, v in sums.items())
    return f"*{name}* (first rows as ranked in gold): " + "; ".join(
        f"{row[0]}: " + ", ".join(f"{c} {fmt(row[i + 1])}" for i, c in enumerate(cols)) for row in rows[:5])


src = (H / "TRUTH_TABLE.draft.md").read_text()
out, n = [], 0
for ln in src.splitlines():
    if ln.startswith("| T") and "[fill from gold]" in ln:
        q = ln.split("|")[1].strip()
        ref = " <br> ".join(summarise(k, r) for k, r in G[q]["readings"].items())
        ln = ln.replace("[fill from gold]", ref); n += 1
    out.append(ln)
txt = "\n".join(out) + "\n"
txt = txt.replace("# DG-1 v1 truth table — E012 (TB01–TB07, TJ01–TJ03): DRAFT, NOT FROZEN",
                  "# DG-1 v1 truth table — E012 (TB01–TB07, TJ01–TJ03)")
txt = txt.replace("**To freeze on E012 day (PROTOCOL.md step F4):**",
                  "**Filled 2026-12-05 by `fill_truth_table.py` from the merged gold (`b6a3d7f4…`), before any E012 output existed.** Original drafting note:")
(H / "TRUTH_TABLE.md").write_text(txt)
print(f"filled {n} rows -> TRUTH_TABLE.md; remaining [fill: {txt.count('[fill')}")
