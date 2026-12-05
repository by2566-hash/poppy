"""Fill the E012 and M2 placeholders (double braces) of poster_draft.md, blog_draft.md, outline.md and limitations.md from the E012 report summary and
SCORER.json (via e012_numbers.py). Writes <name>_final.md next to the drafts; the drafts are not edited.
Stops if any placeholder is left. Zero API calls.
usage: ~/.poppy/venv/bin/python docs/report/fill_drafts.py [report.json] [--allow-dryrun --out DIR]"""
import argparse, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import e012_numbers as N

ap = argparse.ArgumentParser()
ap.add_argument("json", nargs="?", default=str(N.DEFAULT)); ap.add_argument("--allow-dryrun", action="store_true"); ap.add_argument("--out", default=str(HERE))
a = ap.parse_args()
V, J = N.load(a.json, allow_dryrun=a.allow_dryrun)
left = 0
for name, src in (("poster", "poster_draft.md"), ("blog", "blog_draft.md"), ("outline", "outline.md"), ("limitations", "limitations.md")):
    t = N.fill((HERE / src).read_text(), V)
    rest = sorted(set(re.findall(r"\{\{[^}]+\}\}", t)))
    left += len(rest)
    head = (f"*Filled from `{Path(a.json).name}` ({J['mode']}) by `fill_drafts.py`; statement: {V['E012.STATEMENT']}.*\n\n" if J["mode"] == "e012"
            else f"*TEST FILL from a {J['mode']} report: these are NOT E012 numbers.*\n\n")
    out = Path(a.out) / f"{name}_final.md"
    out.write_text(head + t)
    print(f"wrote {out}" + (f"; UNFILLED: {rest}" if rest else ""))
sys.exit(1 if left else 0)
