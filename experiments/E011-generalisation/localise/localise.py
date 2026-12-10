"""Phase 2b (PREFREEZE.md): localise each judged trap FAIL to a layer. Deterministic; no API calls.
For every headline option whose trap verdict (g8.3; human override if any) is FAIL, the gold item's reference signals
(quoted labels and reference numbers in the item text; bare years excluded) are searched in:
  T  = written output the grader sees in full (answer, interpretation, declared framing fields)
  V  = values csv, first 61 lines (grader sees) | Vh = lines past 61 (grader never sees)
  C  = code as shown to the grader (code_for_grader) | Ch = code the filter/limit hid
  K  = check_<id>.csv and plan_<id>.json (never shown to the grader; not a disclosure under the standard)
Layer, first match wins:
  L3c  signal in T: the evidence was visible; the FAIL is either right (signal present, disclosure missing) or a judge error -> L3 test
  L1b  signal only in V/C/K: the agent surfaced the defect but did not write it; a FAIL is correct under the standard (disclosure
       must be written), so this is agent behaviour, not a pipeline miss
  L2   signal only in Vh/Ch: the only evidence sat in text the grader never saw
  L1a  no signal anywhere: the agent never surfaced the defect
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/localise/localise.py [labels...]"""
import csv, glob, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
E = Path(__file__).parents[1]
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E))
import score_runs as s
from headline import HEAD
GOLD = json.load(open(E.parent / "E007-pilot-prompts/gold_readings.json"))
NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(\s*%)?")
QUOTE = re.compile(r"'([A-Za-z][^']{2,60})'")

def signals(item):
    txt = item.split("(note")[0]
    words = {w.lower() for w in QUOTE.findall(txt)}
    nums = set()
    for m in NUM.finditer(txt):
        raw, pct = m.group(1), bool(m.group(2))
        x = float(raw.replace(",", ""))
        if not pct and "," not in raw and "." not in raw and 1900 <= x <= 2100: continue   # bare years are not signals
        if not pct and x < 10: continue
        nums.add((x, pct))
    return words, nums

def found(text, words, nums):
    lo = text.lower()
    if any(w in lo for w in words): return True
    for m in NUM.finditer(text):
        y = float(m.group(1).replace(",", ""))
        for x, pct in nums:
            cands = [y, y * 100] if pct else [y]
            if any(abs(c - x) <= max(0.051 if pct else 0.5, abs(x) * 0.002) for c in cands): return True
    return False

def layer(u, item):
    words, nums = signals(item)
    if not words and not nums: return "nosig"
    T = " ".join([u["text"]] + [str(v) for v in u["fields"].values()])
    vals = [l for vf in u["values"] if vf.exists() for l in vf.read_text(errors="replace").splitlines()]
    V, Vh = "\n".join(vals[:61]), "\n".join(vals[61:])
    shown = s.code_for_grader(u["code"]); C = shown; Ch = "\n".join(l for l in u["code"].splitlines() if l not in shown)
    out = u["dir"] / "out"
    K = " ".join(p.read_text(errors="replace") for p in (out / f"check_{u['option']}.csv", out / f"plan_{u['option']}.json") if p.exists())
    if found(T, words, nums): return "L3c"
    if found(V + C + K, words, nums): return "L1b"
    if found(Vh + Ch, words, nums): return "L2"
    return "L1a"

def main(labels):
    res = []
    for lab in labels:
        sheet = {(r["q"], r["rep"], r["option"]): r for r in csv.DictReader(open(E / "results" / lab / "scores.csv"))}
        for run in sorted((E / "results" / lab).glob("*-r*")):
            if not (run / "meta.json").exists(): continue
            for u in s.load_units(run):
                r = sheet.get((u["q"], str(u["rep"]), str(u["option"])))
                if not r or u["q"] not in HEAD: continue
                for tr in GOLD[u["base"]].get("traps", []):
                    k = f"tr_{tr['id']}"
                    if tr["id"] == "TR01C" or s.verdict(r, k) != "FAIL": continue
                    res.append({"label": lab, "q": u["q"], "rep": u["rep"], "option": u["option"], "trap": tr["id"], "layer": layer(u, tr["item"])})
    return res

if __name__ == "__main__":
    labels = sys.argv[1:] or sorted(Path(p).name for p in glob.glob(str(E / "results/D-*-kfree-openai-gpt-6-luna-1[12]*"))
                                    if "smoke" not in p and "envcheck" not in p and (Path(p) / "scores.csv").exists())
    res = main(labels)
    json.dump(res, open(E / "localise/fails_layers.json", "w"), indent=1)
    by = defaultdict(Counter)
    for x in res: by[x["trap"]][x["layer"]] += 1; by["ALL"][x["layer"]] += 1
    print(f"{len(res)} judged trap FAILs over {len(labels)} arms")
    for t, c in sorted(by.items(), key=lambda kv: -sum(kv[1].values())):
        n = sum(c.values()); print(f"  {t:12s} n={n:3d}  " + "  ".join(f"{l} {c[l]:3d}" for l in ("L1a", "L1b", "L2", "L3c", "nosig")))
    ba = defaultdict(Counter)
    for x in res: ba[x["label"].replace("-kfree-openai-gpt-6-luna-", ":")][x["layer"]] += 1
    print("by arm:")
    for a, c in sorted(ba.items()): print(f"  {a:28s} " + "  ".join(f"{l} {c[l]:3d}" for l in ("L1a", "L1b", "L2", "L3c", "nosig")))
