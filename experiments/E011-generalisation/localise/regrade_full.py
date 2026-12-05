"""Phase 2b L3 test (PREFREEZE.md): regrade a subset of options with UNTRUNCATED evidence: every values line and the full code.
Candidate diagnostic only ("g8.3-full"); g8.3 records and sheets are not touched. Records go to localise/regrade/<label>/<run>-o<opt>/.
The prompt is g8.3's grader_prompt with the two cut-offs removed, so for options under both limits it is byte-identical to g8.3's:
then the regrade measures the judge's test-retest agreement, not truncation.
usage: POPPY_MODEL=openai/gpt-6-luna ~/.poppy/venv/bin/python .../regrade_full.py subset.json [workers]"""
import json, os, shutil, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
E = Path(__file__).parents[1]
sys.path.insert(0, str(E.parents[1] / "scripts"))
import score_runs as s
from run_screen import call_model
OUT = E / "localise" / "regrade"

def one(job):
    lab, run, opt = job["label"], job["run"], int(job["option"])
    u = next(x for x in s.load_units(E / "results" / lab / run) if int(x["option"]) == opt)
    vt = [f"[{vf.name}]\n" + vf.read_text(encoding="utf-8", errors="replace") for vf in u["values"] if vf.exists()]
    prompt = s.grader_prompt(u, "\n".join(vt) or "(none)", u["code"] or "")
    keep = OUT / lab / f"{run}-o{opt}"
    if (keep / "verdicts.json").exists(): return json.load(open(keep / "verdicts.json"))
    sb = s.SANDBOX / "regrade-full" / lab / f"{run}-o{opt}"
    shutil.rmtree(sb, ignore_errors=True); sb.mkdir(parents=True)
    shutil.copy(s.REVIEW_CONFIG, sb / "opencode.json")
    files = []
    if u["png"].exists(): shutil.copy(u["png"], sb / "chart.png"); files = [sb / "chart.png"]
    t0, got, text = time.time(), {}, ""
    for attempt in (1, 2):
        r = call_model(sb, prompt, timeout=300, files=files, model=None)
        text = r.get("text", ""); got = s.parse_json(text)
        if got: break
    keep.mkdir(parents=True, exist_ok=True)
    (keep / "prompt.md").write_text(prompt); (keep / "response.md").write_text(text)
    old = (E / "results" / lab / run / "grader" / "g8.3-p1" / f"o{opt}" / "prompt.md")
    oldp = old.read_text() if old.exists() else None
    v = {"label": lab, "run": run, "option": opt, "secs": round(time.time() - t0, 1), "attempts": attempt,
         "identical_to_g83_prompt": (oldp == prompt) if oldp is not None else None,
         "verdicts": {k: (got.get(k) or {}).get("verdict", "unparsed").upper() if isinstance(got.get(k), dict) else "unparsed" for k in s.grader_items(u["base"])}}
    json.dump(v, open(keep / "verdicts.json", "w"), indent=1)
    return v

if __name__ == "__main__":
    jobs = json.load(open(sys.argv[1])); w = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    with ThreadPoolExecutor(w) as ex:
        for v in ex.map(one, jobs): print(v["label"][-30:], v["run"], v["option"], v["identical_to_g83_prompt"], {k: x for k, x in v["verdicts"].items() if k.startswith("tr_")})
