"""Fill PREFREEZE addendum A7 (M2 human check and g8.4 validation) from validate.py's saved output. Zero API calls.
Only the numbers come from the run; the text below is fixed now (2026-12-04), before any label exists.
Inputs:  m2-human-check/validate_output.txt   (python3 validate.py | tee validate_output.txt)
         E012-heldout/SCORER.json              (pipeline/scorer_choice.py), optional
Output:  m2-human-check/A7_filled.md  (paste over the A7 placeholder in PREFREEZE.md; nothing else is edited)
usage: python3 experiments/E011-generalisation/m2-human-check/fill_a7.py [validate_output.txt] [out.md]"""
import json, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent
src = Path(sys.argv[1]) if len(sys.argv) > 1 else H / "validate_output.txt"
out = Path(sys.argv[2]) if len(sys.argv) > 2 else H / "A7_filled.md"
SCORER = H.parents[1] / "E012-heldout" / "SCORER.json"
RX = re.compile(r"^\s+(?P<name>.+?)\s+(?P<k>\d+)/\s*(?P<n>\d+) =\s+(?P<p>\S+)\s+\[(?P<lo>[^,]+), (?P<hi>[^\]]+)\]\s+kappa (?P<kap>\S+)\s+AC1 (?P<ac1>\S+)\s+disagree (?P<d>\d+)")
lines = src.read_text().splitlines()
sets, g84, cur, extra = {}, {}, None, {}
for ln in lines:
    if m := re.match(r"^human labels: (.+)$", ln): extra["labels"] = m[1]
    elif m := re.match(r"^(S[1-6])\b", ln): cur = m[1]; sets[cur] = {"rows": [], "rule": ""}   # header "S1 TR01 re-judge" (bug fixed 12-05)
    elif ln.startswith("g8.4 validation"): cur = "G84"
    elif (m := RX.match(ln)) and cur:
        row = m.groupdict(); row["name"] = row["name"].strip()
        (g84.setdefault("rows", []) if cur == "G84" else sets[cur]["rows"]).append(row)
    elif "-> EXTEND" in ln and cur in sets: sets[cur]["rule"] = "**extend to 20 → UNVALIDATED** (no extension, Bo 12-05)"
    elif "within the M2 rule" in ln and cur in sets: sets[cur]["rule"] = "within"
    elif m := re.match(r"^\s+items with g8\.4 verdicts: (\S+)", ln): g84["have"] = m[1]
    elif m := re.match(r"^\s+loosening: (g8\.\d) PASS on human-FAIL items (\S+)\s+\[(.+)\]", ln): g84[f"loose_{m[1]}"] = f"{m[2]} [{m[3]}]"
    elif m := re.match(r"^\s+g8\.4 pass-to-pass flips \(pairwise, these items\): (.+)$", ln): g84["flips"] = m[1]
    elif m := re.match(r"^\s+(S[1-6]): n=(\d+)\s+g8\.3 (\S+)\s+g8\.4 (\S+)\s+re-judge (\S+)", ln): g84.setdefault("byset", []).append(m.groups())
    elif m := re.match(r"^Adoption rule.*-> (.+)$", ln): g84["decision_line"] = ln.strip(); g84["decision"] = m[1]
cell = lambda r: f"{r['k']}/{r['n']} = {r['p']} [{r['lo'].strip()}, {r['hi'].strip()}] | {r['kap']} | {r['ac1']} | {r['d']}"
WHAT = {"S1": "TR01 re-judgement", "S2": "TR04/TR06 re-judgement", "S3": "FACTOR (g8.3 FAILs, round 2)", "S4": "DG-1 as labelled; asked-window direction",
        "S5": "question fidelity", "S6": "other trap families (g8.3)"}
md = [f"## A7. M2 human check and g8.4 validation (filled by `m2-human-check/fill_a7.py` from `validate_output.txt`)", "",
      f"- **Labels.** Bo, blind, {extra.get('labels', '[missing]')}. Labelled before seeing any g8.3, g8.4, re-judge or LLM label on these items. [obs]",
      "- **Measures.** Agreement with a Wilson 95% CI; Cohen's κ and Gwet's AC1 (AC1 is stable when one label dominates). Trap items are compared as FAIL vs not-FAIL, which is what silent-error counts. [method fixed 12-04]",
      "", "### Per set: the LLM label each set was built to check, vs Bo", "",
      "| Set | Checks | Label compared with Bo | Agreement [Wilson 95%] | κ | AC1 | Disagree | M2 rule (≥ 2 of 10 → extend) |", "|---|---|---|---|---|---|---|---|"]
for s in sorted(sets):
    for j, r in enumerate(sets[s]["rows"]):
        md.append(f"| {s if j == 0 else ''} | {WHAT.get(s, '') if j == 0 else ''} | {r['name']} | {cell(r)} | {sets[s]['rule'] if j == 0 else ''} |")
md += ["", "### g8.4 validation on the 40 trap items (S1, S2, S3, S6)", "",
       f"- Items with g8.4 verdicts: {g84.get('have', '[missing]')}.", "",
       "| Scorer | Comparison | Agreement with Bo [Wilson 95%] | κ | AC1 | Disagree |", "|---|---|---|---|---|---|"]
for r in g84.get("rows", []):
    md.append(f"| {r['name'].split(' (')[0]} | {r['name'].split(' (')[1].rstrip(')') if ' (' in r['name'] else ''} | {cell(r)} |")
md += ["", f"- **Loosening check** (PASS on items Bo labels FAIL): g8.3 {g84.get('loose_g8.3', '[missing]')}; g8.4 {g84.get('loose_g8.4', '[missing]')}. [obs]",
       f"- **Pass-to-pass flips (g8.4):** {g84.get('flips', '[missing]')}. [obs]",
       "- **By set** (items agreeing with Bo, FAIL vs not): " + ("; ".join(f"{s} n={n}: g8.3 {a}, g8.4 {b}, re-judge {c}" for s, n, a, b, c in g84.get("byset", [])) or "[missing]") + ". [obs]",
       "", "### Decision (mechanical; rule fixed in A6 before any label existed)", "",
       f"- `validate.py`: {g84.get('decision_line', '[missing]')}"]
if SCORER.exists():
    sc = json.loads(SCORER.read_text())
    md.append(f"- `scorer_choice.py` → `SCORER.json`: scorer **{sc['scorer']}**" + (f"; re-judge rejected by M2 and kept on g8.3 for E012: {', '.join(sc['revert'])}" if sc.get("revert") else "; no re-judge rule rejected") + ".")
else:
    md.append("- `scorer_choice.py` not run yet (`SCORER.json` missing).")
ext = [s for s in sorted(sets) if sets[s]["rule"].startswith("**extend")]
if not sets: raise SystemExit("STOP: no per-set rows parsed from validate_output.txt")
# unsure flags and their concentration (labels are in; the key may now be read)
import csv
lab = {r["item_id"]: r for r in csv.DictReader(open(H / "bo_labels.csv"))}
key = {k["item_id"]: k for k in json.load(open(H / "unblind" / "key.json"))}
uns = lambda i: str(lab[i].get("unsure", "")).strip().lower() not in ("", "0", "no", "false")
by = {s: sum(1 for i in lab if key[i]["set"][:2] == s and uns(i)) for s in sorted(sets)}
vr = json.load(open(H / "validation_rows.json"))
loose = [r for r in vr if r["h"] == "FAIL" and r["g84"] == "PASS"]
md += [f"- **Unsure flags.** Bo marked {sum(uns(i) for i in lab)}/{len(lab)} labels unsure: " + ", ".join(f"{s} {n}" for s, n in by.items()) + "."
       f" g8.4's {len(loose)} loosening items: {sum(uns(r['i']) for r in loose)} unsure; in S3 (FACTOR) {sum(uns(r['i']) for r in loose if r['set'] == 'S3')}/{sum(1 for r in loose if r['set'] == 'S3')}. [obs]",
       "- **One labeller, 10 items per set** (sets chosen to be hard). [obs]"]
md += [f"- **M2 rule:** " + (f"sets {', '.join(ext)} triggered \"extend to 20\". Bo decided (12-05) not to extend; per the rule these measures are reported as **UNVALIDATED**: S3 FACTOR (g8.3), S5 question fidelity FULL/NARROWED labels (qf 7/10), S6 other trap families (g8.3). Asked-window and full-span direction are validated (10/10)." if ext else "no set needs extending."),
       "- **What this does not show** [inf]: one human labeller; 10 items per set; agreement on these items, chosen to be hard, is a floor-to-typical estimate, not a population rate.",
       "- **Unsealed now:** `m2-human-check/unblind/SEALED_g84_headline_shift.txt` (dev headline shift under g8.4) may be opened and reported in A2/A7."]
missing = sum("[missing]" in x for x in md)
out.write_text("\n".join(md) + "\n")
print(f"wrote {out} ({len(md)} lines; {missing} lines with [missing])")
