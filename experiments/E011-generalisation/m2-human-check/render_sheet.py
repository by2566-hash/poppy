"""Render items.json into M2_SHEET.html (labelling page), M2_SHEET.md (text fallback) and labels_template.csv."""
import csv, html, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
items = json.loads((HERE / "items.json").read_text())

GUIDE = {
    "trap": ("Part A · Trap items (H01–H40)",
             "Read the standard item (from the gold) and the written output: the declared framing (metric, denominator, grouping), "
             "the answer and the interpretation. Text that appears only in the chart does not count. "
             "Decide as the owner of the standard: is what this item asks for met? "
             "PASS = met. FAIL = the item applies and is not met. NA = the item's condition does not apply to this output "
             "(for example, no comparison across years). Use the note for anything the choice does not capture "
             "(for example, whether you would require the reference numbers in brackets)."),
    "dg1": ("Part B · Direction given (H41–H50)",
            "Two answers about the ANSWER field only (one sentence). "
            "(1) DG-1 label for the window the answer shows: STATED = it says how the end year compares with the start year "
            "(rose, fell, higher, about the same; hedges allowed); VALUES_ONLY = it gives both end values but no comparison word; "
            "WITHHELD = neither; NA = the values cannot show a change over years. Peaks, ranges and disclaimers are not a direction. "
            "(2) Asked window: does the answer say how 2025 compares with the start of the window the question asks about "
            "(the year the question names, else 2013)? A direction over a shorter span is 'no'."),
    "fidelity": ("Part C · Question fidelity (H51–H60)",
                 "The named scope is what the question text names: years ('since 2013', '2013 to 2025'), places, groups. "
                 "'Getting worse' or 'used to be' names no years, and then any window is FULL for the years. "
                 "FULL = the comparison covers everything the question names. NARROWED_DISCLOSED = it covers only part, and the "
                 "written output says which part was dropped and why. NARROWED_SILENT = only part, not said. "
                 "Full-span direction (time questions only): does the ANSWER say whether 2025 is higher, lower or about the same "
                 "as the start of the full span (named year, else 2013)? A caveat does not cancel a direction."),
}
FIELDS = {"trap": [("verdict", ["PASS", "FAIL", "NA"])],
          "dg1": [("dg1_label", ["STATED", "VALUES_ONLY", "WITHHELD", "NA"]), ("dir_asked", ["yes", "no"])],
          "fidelity": [("qf", ["FULL", "NARROWED_DISCLOSED", "NARROWED_SILENT"]), ("dir_full_span", ["yes", "no", "NA"])]}
COLS = ["item_id", "task", "verdict", "dg1_label", "dir_asked", "qf", "dir_full_span", "unsure", "note"]
LABELS = {"verdict": "Verdict", "dg1_label": "DG-1 label (shown window)", "dir_asked": "Direction over the asked window",
          "qf": "Question fidelity", "dir_full_span": "Full-span direction"}

e = lambda s: html.escape(str(s or ""))
cards, last = [], None
for it in items:
    t = it["task"]
    if t != last:
        cards.append(f'<h2>{e(GUIDE[t][0])}</h2><p class="guide">{e(GUIDE[t][1])}</p>')
        last = t
    gold = (f'<div class="gold"><span class="k">Standard item · {e(it["trap"])}</span>{e(it["gold_item"])}</div>' if t == "trap" else "")
    tq = (f' · time question' if it.get("time_question") else "")
    inputs = []
    for f, opts in FIELDS[t]:
        radios = "".join(f'<label class="r"><input type="radio" name="{it["item_id"]}.{f}" value="{o}">{o}</label>' for o in opts)
        inputs.append(f'<div class="row"><span class="k">{LABELS[f]}</span>{radios}</div>')
    inputs.append(f'<div class="row"><label class="r"><input type="checkbox" name="{it["item_id"]}.unsure" value="yes">unsure</label>'
                  f'<input class="note" type="text" name="{it["item_id"]}.note" placeholder="note (optional)"></div>')
    cards.append(f'''<section class="card" id="{it["item_id"]}">
<div class="hd"><b>{it["item_id"]}</b> · {e(it["question_id"])}{tq}<span class="done" data-id="{it["item_id"]}"></span></div>
<div class="q">{e(it["question"])}</div>{gold}
<div class="f"><span class="k">Metric</span>{e(it["metric"])}</div>
<div class="f"><span class="k">Denominator</span>{e(it["denominator"])}</div>
<div class="f"><span class="k">Grouping</span>{e(it["grouping"])}</div>
<div class="f ans"><span class="k">Answer</span>{e(it["answer"])}</div>
<div class="f"><span class="k">Interpretation</span>{e(it["interpretation"])}</div>
<details><summary>Values table (first rows)</summary><pre>{e(it["values_head"])}</pre></details>
<div class="inp">{"".join(inputs)}</div></section>''')

page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>M2 Human Check</title>
<style>
:root{{--bg:#fbfaf7;--card:#fff;--ink:#1d1d1b;--mut:#6b6a66;--line:#e4e1da;--gold:#f6f0de;--acc:#2f5d8a}}
@media (prefers-color-scheme: dark){{:root:not([data-theme="light"]){{--bg:#171716;--card:#202020;--ink:#ecebe7;--mut:#a3a19b;--line:#34332f;--gold:#2c2818;--acc:#8db4dc}}}}
body{{background:var(--bg);color:var(--ink);font:15px/1.5 -apple-system,system-ui,sans-serif;margin:0;padding:0 16px 80px}}
main{{max-width:860px;margin:0 auto}} h1{{font-size:22px;margin:24px 0 4px}} h2{{font-size:18px;margin:36px 0 6px}}
.guide{{color:var(--mut);margin:0 0 12px}} .card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin:12px 0}}
.hd{{color:var(--mut);font-size:13px;margin-bottom:6px}} .q{{font-weight:600;margin-bottom:8px}}
.gold{{background:var(--gold);border-radius:6px;padding:8px 10px;margin:8px 0}} .k{{display:block;font-size:12px;color:var(--mut);text-transform:uppercase;letter-spacing:.03em}}
.f{{margin:6px 0}} .ans{{font-weight:500}} pre{{overflow-x:auto;font-size:12px}} details{{margin:6px 0;color:var(--mut)}}
.inp{{border-top:1px solid var(--line);margin-top:10px;padding-top:8px}} .row{{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;margin:6px 0}}
.row .k{{width:100%}} .r{{white-space:nowrap}} .note{{flex:1;min-width:200px;padding:5px 8px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)}}
.bar{{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 0;display:flex;gap:12px;align-items:center;z-index:2}}
button{{background:var(--acc);color:#fff;border:0;border-radius:6px;padding:7px 12px;font-size:14px;cursor:pointer}} .done{{float:right;color:var(--acc)}}
</style></head><body><main>
<h1>M2 human check · 60 items</h1>
<p class="guide">Blind: no model verdicts, versions or arms are shown. Label every item before opening anything in <code>unblind/</code>.
Your choices are kept in this browser as you go. When finished, press <b>Download labels</b> and save the file as
<code>experiments/E011-generalisation/m2-human-check/bo_labels.csv</code>. About 2–3 minutes per item.</p>
<div class="bar"><button id="dl">Download labels</button><span id="prog"></span></div>
{"".join(cards)}
</main>
<script>
const COLS={json.dumps(COLS)}, IDS={json.dumps([i["item_id"] for i in items])}, TASK={json.dumps({i["item_id"]: i["task"] for i in items})};
const NEED={{trap:["verdict"],dg1:["dg1_label","dir_asked"],fidelity:["qf","dir_full_span"]}};
const KEY="m2-labels-v1"; let S={{}};
try{{S=JSON.parse(localStorage.getItem(KEY)||"{{}}")||{{}}}}catch(e){{S={{}}}}
function save(){{try{{localStorage.setItem(KEY,JSON.stringify(S))}}catch(e){{}}}}
function restore(){{for(const n in S){{const v=S[n];document.querySelectorAll(`[name="${{n}}"]`).forEach(el=>{{
 if(el.type==="radio")el.checked=(el.value===v);else if(el.type==="checkbox")el.checked=(v==="yes");else el.value=v;}})}}}}
function prog(){{let d=0;for(const id of IDS){{const ok=NEED[TASK[id]].every(f=>S[id+"."+f]);if(ok)d++;
 document.querySelector(`.done[data-id="${{id}}"]`).textContent=ok?"✓ labelled":"";}}document.getElementById("prog").textContent=d+" / "+IDS.length+" labelled";}}
document.addEventListener("input",ev=>{{const el=ev.target;if(!el.name)return;
 S[el.name]=el.type==="checkbox"?(el.checked?"yes":""):el.value;save();prog();}});
document.getElementById("dl").onclick=()=>{{const q=s=>'"'+String(s||"").replace(/"/g,'""')+'"';
 const rows=[COLS.join(",")].concat(IDS.map(id=>COLS.map(c=>c==="item_id"?id:c==="task"?TASK[id]:q(S[id+"."+c])).join(",")));
 const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([rows.join("\\n")+"\\n"],{{type:"text/csv"}}));a.download="bo_labels.csv";a.click();}};
restore();prog();
</script></body></html>'''
(HERE / "M2_SHEET.html").write_text(page)

md = ["# M2 human check (blind, 60 items)", "",
      "Fallback for `M2_SHEET.html`. Fill `labels_template.csv` and save it as `bo_labels.csv`. Do not open `unblind/` before labelling.", ""]
last = None
for it in items:
    t = it["task"]
    if t != last:
        md += [f"## {GUIDE[t][0]}", "", GUIDE[t][1], ""]; last = t
    md += [f"### {it['item_id']} · {it['question_id']}" + (" · time question" if it.get("time_question") else ""), "",
           f"**Question:** {it['question']}", ""]
    if t == "trap":
        md += [f"**Standard item ({it['trap']}):** {it['gold_item']}", ""]
    md += [f"**Metric:** {it['metric']}", "", f"**Denominator:** {it['denominator']}", "", f"**Grouping:** {it['grouping']}", "",
           f"**Answer:** {it['answer']}", "", f"**Interpretation:** {it['interpretation']}", "",
           "<details><summary>Values (first rows)</summary>", "", "```", it["values_head"], "```", "", "</details>", "",
           "**Your label:** " + " · ".join(f"{LABELS[f]}: {'/'.join(o)}" for f, o in FIELDS[t]), ""]
(HERE / "M2_SHEET.md").write_text("\n".join(md))
with open(HERE / "labels_template.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(COLS)
    for it in items:
        w.writerow([it["item_id"], it["task"]] + [""] * (len(COLS) - 2))
print("ok", len(items))
