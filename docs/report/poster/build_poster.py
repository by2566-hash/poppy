"""Poster (48 × 36 in, landscape) from the dev figures and, once it exists, the E012 report summary. Zero API calls.
Copy lives here; numbers come from analysis/master_table.md (dev, quoted below) and experiments/E012-heldout/report.json
via docs/report/e012_numbers.py. Before E012: the held-out panel is a stub and the headline shows the dev part only.
After E012: the headline is the pre-written version matching the pre-registered statement (SUPPORTED vs not).
Outward names only. usage: ~/.poppy/venv/bin/python docs/report/poster/build_poster.py
env: E012_JSON (report summary path), E012_ALLOW_DRYRUN=1 (tests), POSTER_OUT (output folder, tests)."""
import json, os, sys, textwrap
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
REP = HERE.parent
FIGS = Path(os.environ.get("FIGS_DIR") or REP / "figs")
OUT = Path(os.environ.get("POSTER_OUT") or HERE)
sys.path.insert(0, str(REP))
import e012_numbers as N   # noqa: E402

SURF, INK, INK2, MUTED, TINT, BLUE = "#fcfcfb", "#0b0b0b", "#52514e", "#a3a29b", "#eaf2fc", "#2a78d6"
plt.rcParams.update({"font.family": "DejaVu Sans"})
jpath = Path(os.environ.get("E012_JSON") or N.DEFAULT)
V = None
if jpath.exists():
    try:
        V, J = N.load(jpath, allow_dryrun=bool(os.environ.get("E012_ALLOW_DRYRUN")))
    except SystemExit as e:
        print(e); V = None

TITLE = "Checking every step: an eval layer that caught our agent getting worse"
SUB = "NYU Center for Data Science × Honda Research Institute (99P Labs) · capstone 2026 · team Poppy"
if V:
    HEAD = V["E012.HEADLINE"]
else:
    HEAD = ("Guided by a per-step eval layer, one general rule lowered a data-analysis agent's silent errors from 76% to 31% in one same-day "
            "development test (7 questions × 2 reps; −45 points [−59, −27]) without the agent going quiet on its answer. Held-out test: [E012].")
M2A = (V or {}).get("M2.AGREE") or ("the re-judged recording-change items on 19 of 20 (TR01 10/10, TR04/TR06 9/10; g8.3 alone 6/20)"
                                     if N.SCORER.exists() and json.loads(N.SCORER.read_text())["scorer"] == "g83rj" else "[M2]")
SETUP = ("Setup  ·  vague newsroom question → agent (GPT-6 Luna, 50 steps) writes several framed options, each a chart + answer → eval layer: "
         "gold trap items, machine checks, LLM grader, blind re-judge readers, DG-1 (\"did it give the direction?\"), question fidelity "
         "(\"did it answer the years asked?\")  ·  NYC crash records 2013–2025")
COLS = [
    ("1 · Silent errors are common; one general rule removed many",
     ["A silent error looks fine but fails a check a careful analyst would make: an undisclosed data limit, an unsupported claim, an unsourced number.",
      "D v2 (original prompt): 82% of options on 7 dev questions (one run). Round-3 candidate: 31% (round 3) and 30% (round 4), other runs.",
      "The one same-day test of the last rule: kept base 76% → round-3 candidate 31%, −45 points [−59, −27]; asked-years direction 79% → 100%. Dev questions the rule was written from."],
     [(["fig1_silent_error_by_arm.png"], .55), (["fig3_tradeoff.png"], .45)]),
    ("2 · Our eval caught our own improvement making things worse",
     ["v4 added a conclusion guard against overclaiming. Removing it changed silent-error by −4 points [−27, +21]: silent-error could not see what it did.",
      "DG-1 could. Answers giving the direction on Time questions: D v2 84%, v4 18% (12-03); same-day ablation 4% with the guard, 96% without.",
      "Dropped. Two later candidates were rejected the same way: a wording that narrowed the years asked (95% → 30%), and a required caveat field (61% vs 78%, CI −32 to 0; past the pre-set 10-point limit)."],
     [(["fig2_overcaution_regression.png"], .62), ([], .38)]),
    ("3 · Measure the measurement",
     ["Run noise: the same prompt, simply run again, moved silent-error by up to 14 points and asked-years direction by up to 22 (two sessions, same day). So arms always run side by side.",
      f"Grader error: of 235 judged recording-change misses, 69 (29%) were the grader's on re-judgement. Re-judges are LLM readers; a blind human check of 60 items: chosen scorer agreed on {M2A}.",
      "When the agent found a data problem but did not write it, the strongest correlate was a rule tying that finding to the conclusion: 73% missed without one, 6% with one."],
     [(["fig4_run_noise.png"], .45), (["fig5_miss_localisation.png", "fig6_l1b_rule.png"], .55)]),
]
GATES = ("Four gates for any change:  (1) general wording, no column, year or value  ·  (2) an ablation shows it is needed  ·  "
         "(3) no harm to \"did it answer\"  ·  (4) passes the held-out set.  Rules and file hashes registered before every run; of six changes run, three kept, three rejected.")
LIMITS = ("Limits: one model, one dataset; 7–25 questions per comparison, 1–2 reps; LLM judges with a 60-item human check; dev questions reused "
          "across rounds; gold and traps written by us; E012 is the only held-out evidence for the last rule.")
TAKE = ("Pair every error metric with a metric of whether the question was answered. Fix the success rule before the run, and run "
        "what you compare side by side. Check the checker: part of what looks like agent failure is grader failure.")
if V:
    HELD = [f"10 new questions (9 in the headline) frozen before the last change; D v2, kept base and final harness, 2 reps, same blocks; one scoring view ({V['E012.SCORER']}).",
            f"Silent-error: D v2 {V['E012.SE_A']}, kept base {V['E012.SE_B']}, final {V['E012.SE_C']}. Final − D v2 {V['E012.CA_SE']}; final − kept base {V['E012.CB_SE']}.",
            f"Direction given over the asked years: D v2 {V['E012.DGR_A_P']}, final {V['E012.DGR_C_P']}. Recording-change rule, gate 4: {V['E012.GATE4']}.",
            f"Pre-registered statement 'the final harness generalises': {V['E012.STATEMENT']}. Reported as it is; no re-run."]
else:
    HELD = ["10 new questions (9 in the headline) frozen before the last change; D v2, kept base and final harness, 2 reps, same blocks; one scoring view, rules fixed in advance.",
            "Silent-error final − D v2: [E012] · final − kept base: [E012] · direction given over the asked years: [E012].",
            "Statement 'the final harness generalises': [E012: SUPPORTED / NOT SHOWN / REFUTED]. Reported whatever it shows."]

W, H = 48, 36
fig = plt.figure(figsize=(W, H), facecolor=SURF)


def text(x, y, s, size, width, color=INK, weight="normal", va="top"):
    fig.text(x, y, "\n".join(textwrap.fill(p, width) for p in s.split("\n")), fontsize=size, color=color, weight=weight, va=va, ha="left", linespacing=1.3)


def box(x0, y0, x1, y1, color):
    fig.patches.append(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0.004,rounding_size=0.01", transform=fig.transFigure,
                                      facecolor=color, edgecolor="none", zorder=-1))


def image(name, x0, y0, x1, y1):
    p = FIGS / name
    ax = fig.add_axes([x0, y0, x1 - x0, y1 - y0]); ax.axis("off")
    if p.exists(): ax.imshow(mpimg.imread(p)); ax.set_anchor("N")
    else: ax.text(0.5, 0.5, f"[missing {name}]", ha="center", va="center", fontsize=24, color=INK2)


text(0.02, 0.975, TITLE, 74, 90, weight="bold")
text(0.02, 0.928, SUB, 30, 160, color=INK2)
box(0.015, 0.826, 0.985, 0.902, TINT)
text(0.025, 0.895, HEAD, 40, 128, weight="bold")
text(0.02, 0.812, SETUP, 25, 200, color=INK2)
xs = [(0.02, 0.325), (0.345, 0.655), (0.675, 0.98)]
for (x0, x1), (head, bullets, figs) in zip(xs, COLS):
    text(x0, 0.775, head, 38, 40, weight="bold", color=BLUE)
    text(x0, 0.735, "\n".join("• " + b for b in bullets), 24, 64)
    top, bottom = 0.595, 0.295
    span = top - bottom
    for row, frac in figs:
        h = span * frac
        for j, f in enumerate(row):
            w = (x1 - x0) / len(row)
            image(f, x0 + j * w, top - h + 0.004, x0 + (j + 1) * w - 0.004, top)
        top -= h
box(0.015, 0.03, 0.62, 0.275, TINT)
text(0.025, 0.268, "Held-out test (E012)", 38, 60, weight="bold", color=BLUE)
text(0.025, 0.228, "\n".join("• " + h for h in HELD), 24, 66)
image("fig7_e012.png", 0.33, 0.04, 0.615, 0.265)
box(0.345, 0.298, 0.655, 0.405, TINT)
text(0.355, 0.398, "The discipline that followed", 30, 60, weight="bold", color=BLUE)
text(0.355, 0.365, GATES, 23, 66)
text(0.64, 0.268, "What we would tell another team", 34, 60, weight="bold", color=BLUE)
text(0.64, 0.228, TAKE, 24, 62)
text(0.64, 0.095, LIMITS, 21, 74, color=INK2)
if V and J.get("mode") != "e012":
    fig.text(0.5, 0.5, f"TEST — {J.get('mode')} numbers, not E012", fontsize=140, color="#e34948", alpha=0.25, ha="center", va="center", rotation=20, weight="bold")
OUT.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT / "poster.pdf"); fig.savefig(OUT / "poster.png", dpi=50)
print(f"wrote {OUT / 'poster.pdf'} and poster.png ({'E012 filled: ' + V['E012.STATEMENT'] if V else 'E012 stub'})")
