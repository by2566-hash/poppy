"""Report and poster figures, dev data only (docs/prompts/e012-prep-and-writing-prompt.md, part 4). Zero API calls.
Numbers come from experiments/E011-generalisation/analysis/master_table.py (imported: one source of truth) and from saved
script outputs (localise/split.txt, analysis/l1b_diagnosis.txt), parsed at run time. E012 panels are stubs.
No g8.4 result is read. usage: ~/.poppy/venv/bin/python docs/report/figs/make_figs.py"""
import re, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import os, json
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = Path(os.environ.get("FIGS_OUT") or HERE)            # FIGS_OUT: write elsewhere (tests)
E012_JSON = Path(os.environ.get("E012_JSON") or ROOT / "experiments" / "E012-heldout" / "report.json")
ALLOW_DRYRUN = bool(os.environ.get("E012_ALLOW_DRYRUN"))    # tests only: accept a dry-run report.json
E = ROOT / "experiments" / "E011-generalisation"
sys.path.insert(0, str(E / "analysis")); sys.path.insert(0, str(E))
import master_table as M   # noqa: E402

# palette: reference instance (dataviz references/palette.md), light mode, print
SURF, INK, INK2, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#a3a29b", "#e6e5e0"
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": MUTED, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "axes.facecolor": SURF, "figure.facecolor": SURF,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
                     "axes.axisbelow": True, "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left"})
NOTE = "dev data (E011 questions); question-cluster bootstrap 95% CI"


def save(fig, name, note=NOTE):
    fig.text(0.01, -0.02, note, fontsize=8.5, color=INK2, ha="left", va="top")
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight"); plt.close(fig); print("wrote", name)


common = set(M.COMMON)
ARM = {lab: (name, date) for name, lab, date, kind in M.ARMS}
SHORT = {"D-v2-kfree-openai-gpt-6-luna-1203": "D v2 (12-03)", "D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1203": "v4 (12-03)",
         "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r2": "kept base (r2)", "D-v2-plan5-CBT-kfree-openai-gpt-6-luna-1204r2": "+ rule, round-2 wording (r2)",
         "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r3": "kept base (r3)", "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r3": "round-3 candidate (r3)",
         "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r4": "round-3 candidate (r4)", "D-v2-plan6-CBTWdc-kfree-openai-gpt-6-luna-1204r4": "+ required caveat field (r4)"}
meas = {lab: M.measures(lab, common) for lab in SHORT}
CAND = {"D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r3", "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r4"}


def frac(cell):
    m = re.match(r"(\d+)/(\d+)", cell); return int(m[1]) / int(m[2]) if m else None


# ---- fig 1: silent-error by arm, primary view, 7 common questions
fig, ax = plt.subplots(figsize=(7.2, 4.2))
labs = list(SHORT)[::-1]
for i, lab in enumerate(labs):
    k, n, p, lo, hi = meas[lab]["se"]
    c = BLUE if lab in CAND else INK2
    ax.plot([lo, hi], [i, i], color=c, lw=2, solid_capstyle="round")
    ax.plot(p, i, "o", ms=8, color=c, mec=SURF, mew=2)
    ax.text(1.02, i, f"{k}/{n}", va="center", fontsize=9, color=INK2, transform=ax.get_yaxis_transform())
ax.set_yticks(range(len(labs)), [SHORT[l] for l in labs]); ax.set_xlim(0, 1)
ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)); ax.grid(axis="y", visible=False)
ax.set_title("Silent-error by harness, one scoring view (lower is better)")
ax.set_xlabel("options that look fine but fail a check (g8.3 + TR01/TR04/TR06 re-judged)")
save(fig, "fig1_silent_error_by_arm", NOTE + "; 7 questions shared by all arms; r2/r3/r4 = rounds on 12-04 (2 reps), others 1 rep")

# ---- fig 2: the over-caution regression our eval caught (DG-1 as labelled, Time questions)
own = set(M.HEAD)
pairs = [("E011 held-out run, 12-03", [("D v2", "D-v2-kfree-openai-gpt-6-luna-1203"), ("v4", "D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1203")]),
         ("Ablation, 12-03", [("v4", "D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1203abl"), ("v4 − conclusion guard", "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1203abl")])]
fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.6), sharey=True)
for ax, (title, arms) in zip(axs, pairs):
    for j, (nm, lab) in enumerate(arms):
        cell = M.measures(lab, own)["dglab"]; v = frac(cell)
        col = ORANGE if nm.startswith("v4") and "guard" not in nm else BLUE
        ax.bar(j, v, width=0.55, color=col, edgecolor=SURF, linewidth=2)
        ax.text(j, v + 0.03, cell.split(" = ")[1] + f"\n({cell.split(' = ')[0]})", ha="center", va="bottom", fontsize=9.5, color=INK)
    ax.set_xticks([0, 1], [a[0] for a in arms]); ax.set_title(title, fontsize=11); ax.set_ylim(0, 1.18)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)); ax.grid(axis="x", visible=False)
axs[0].set_ylabel("answers that state the direction\n(Time questions, DG-1)")
fig.suptitle("Our own eval caught v4 going silent on direction", x=0.01, ha="left", fontweight="bold", fontsize=12)
fig.tight_layout()
save(fig, "fig2_overcaution_regression", "dev data (E011, 21 headline questions, 1 rep each); DG-1 RULE v1, 2 blind labellers; orange = with the conclusion guard")

# ---- fig 3: silent-error vs asked-window DGR (rounds 2-4: both measured)
fig, ax = plt.subplots(figsize=(6.4, 4.6))
pts = [l for l in SHORT if meas[l]["asked"] != "not labelled"]
for lab in pts:
    x, y = meas[lab]["se"][2], frac(meas[lab]["asked"])
    c = BLUE if lab in CAND else (ORANGE if "CBT-" in lab else INK2)
    ax.plot(x, y, "o", ms=9, color=c, mec=SURF, mew=2)
    off = {"D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r4": (8, -12), "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r3": (8, -4)}.get(lab, (8, 4))
    ax.annotate(SHORT[lab], (x, y), textcoords="offset points", xytext=off, fontsize=9, color=INK2)
ax.set_xlim(0, 1); ax.set_ylim(0, 1.05)
for f in (ax.xaxis, ax.yaxis): f.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
ax.set_xlabel("silent-error (lower is better)"); ax.set_ylabel("asked-window direction given, Time (higher is better)")
ax.set_title("Fewer silent errors without losing the answer")
save(fig, "fig3_tradeoff", "dev data, rounds 2–4 (7 questions × 2 reps); orange = round-2 wording (narrowed the window); blue = round-3 candidate")

# ---- fig 4: day-to-day noise, same prompt
pairs = [("v4", "D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1119", "D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1203", own),
         ("v4", "D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1203", "D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1203abl", own),
         ("kept base", "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r2", "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r3", common),
         ("round-3 candidate", "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r3", "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r4", common)]
fig, ax = plt.subplots(figsize=(7.2, 3.4))
for i, (nm, a, b, qs) in enumerate(pairs[::-1]):
    pa, pb = M.measures(a, qs)["se"][2], M.measures(b, qs)["se"][2]
    ax.plot([pa, pb], [i, i], color=MUTED, lw=2); ax.plot(pa, i, "o", ms=8, color=INK2, mec=SURF, mew=2); ax.plot(pb, i, "o", ms=8, color=BLUE, mec=SURF, mew=2)
    ax.text(max(pa, pb) + 0.02, i, f"{(pb - pa) * 100:+.0f} pts", va="center", fontsize=9, color=INK2)
ax.set_yticks(range(len(pairs)), [f"{nm}: {a.split('luna-')[1]} → {b.split('luna-')[1]}" for nm, a, b, _ in pairs[::-1]])
ax.set_xlim(0, 1); ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)); ax.grid(axis="y", visible=False)
ax.set_title("Same prompt, different run: silent-error moves up to 14 points")
ax.set_xlabel("silent-error, primary view (grey = earlier run, blue = later run)")
save(fig, "fig4_run_noise", "dev data; 21 questions for the E011 pairs, 7 for the round pairs; why every E012 arm runs in the same blocks")

# ---- fig 5: where judged recording-change misses arise (localise/split.txt)
txt = (E / "localise" / "split.txt").read_text().split("Recording change")[1].split("TR01:")[0]
cnt = {m[1]: int(m[2]) for m in re.finditer(r"(L1a|L1b|L1c|L2|L3)\s+(\d+)", txt)}
n = sum(cnt.values())
segs = [("L1a never surfaced", cnt["L1a"], "#a9c8f0"), ("L1b found in the check, not written", cnt["L1b"], BLUE),
        ("L1c related facts written, disclosure missing", cnt["L1c"], "#1a4f8f"), ("L3 grader error", cnt["L3"], ORANGE)]
fig, ax = plt.subplots(figsize=(7.6, 2.6)); left = 0
for nm, v, c in segs:
    ax.barh(0, v / n, left=left, color=c, edgecolor=SURF, linewidth=2, height=0.5)
    ax.text(left + v / n / 2, 0, f"{v}", ha="center", va="center", fontsize=10, color="white" if c != "#a9c8f0" else INK)
    left += v / n
ax.set_xlim(0, 1); ax.set_yticks([]); ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)); ax.grid(False)
ax.legend(handles=[matplotlib.patches.Patch(color=c, label=nm) for nm, v, c in segs], loc="upper center", bbox_to_anchor=(0.5, -0.25),
          ncol=2, frameon=False, fontsize=9)
ax.set_title(f"Judged recording-change misses (n = {n}): agent side vs grader side")
save(fig, "fig5_miss_localisation", "dev data, 10 arms, TR01/TR04/TR06 FAILs; L2 (grader input cut-off) = 0; source localise/split.txt")

# ---- fig 6: L1b with vs without a rule tying the finding to the conclusion
t = (E / "analysis" / "l1b_diagnosis.txt").read_text()
rows = [(nm, *map(int, re.search(rf"(?<!un){key}\s*: L1b (\d+), written (\d+) -> L1b \d+% \[(\d+)%, (\d+)%\]", t).groups()))
        for nm, key in (("no rule for that disclosure", "uninstructed"), ("rule present", "instructed")) ]
fig, ax = plt.subplots(figsize=(5.6, 3.2))
for i, (nm, l1b, wr, lo, hi) in enumerate(rows):
    p = l1b / (l1b + wr)
    ax.bar(i, p, width=0.55, color=[INK2, BLUE][i], edgecolor=SURF, linewidth=2)
    ax.plot([i, i], [lo / 100, hi / 100], color=INK, lw=1.5)
    ax.text(i + 0.32, p, f"{p:.0%}\n({l1b}/{l1b + wr})", va="center", fontsize=9.5)
ax.set_xticks([0, 1], [r[0] for r in rows]); ax.set_ylim(0, 1); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
ax.grid(axis="x", visible=False); ax.set_ylabel("finding seen but not written (L1b)")
ax.set_title("A finding reaches the conclusion when a rule asks for it")
save(fig, "fig6_l1b_rule", "dev data; options with the finding in the agent's trace; Wilson 95% CI; source analysis/l1b_diagnosis.txt")

# ---- fig 7: E012 held-out panels (stub until experiments/E012-heldout/report.json exists)
J = json.loads(E012_JSON.read_text()) if E012_JSON.exists() else None
if J and (J.get("mode") == "e012" or ALLOW_DRYRUN):
    fig, axs = plt.subplots(1, 2, figsize=(7.8, 3.4), gridspec_kw={"width_ratios": [1.25, 1]})
    ax = axs[0]
    rows = [("final − D v2", "C-A|silent-error", BLUE), ("final − kept base", "C-B|silent-error", BLUE), ("kept base − D v2", "B-A|silent-error", INK2)]
    for i, (nm, key, c) in enumerate(rows[::-1]):
        b = J["diff"].get(key)
        if not b: continue
        ax.plot([b["lo"], b["hi"]], [i, i], color=c, lw=2, solid_capstyle="round"); ax.plot(b["d"], i, "o", ms=8, color=c, mec=SURF, mew=2)
        ax.text(max(b["hi"], 0) + 0.03, i, f"{b['d'] * 100:+.0f} pts", va="center", fontsize=9, color=INK2)
    ax.axvline(0, color=MUTED, lw=1); ax.set_yticks(range(3), [r[0] for r in rows[::-1]]); ax.grid(axis="y", visible=False)
    ax.set_xlim(-1, 0.6); ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_title("Silent-error difference (left of 0 = fewer)", fontsize=10.5)
    ax = axs[1]
    for j, k in enumerate("ABC"):
        r = J["per_arm"][k]["asked_dgr"]
        if not r["n"]: continue
        ax.bar(j, r["p"], width=0.55, color=[INK2, INK2, BLUE][j], edgecolor=SURF, linewidth=2)
        ax.text(j, r["p"] + 0.03, f"{r['p']:.0%}\n({r['k']}/{r['n']})", ha="center", va="bottom", fontsize=9)
    ax.set_xticks(range(3), ["D v2", "kept base", "final"]); ax.set_ylim(0, 1.18); ax.set_yticks([0, .2, .4, .6, .8, 1]); ax.grid(axis="x", visible=False)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)); ax.set_title("Direction given, asked years (Time)", fontsize=10.5)
    fig.suptitle(f"Held-out E012: 'the final harness generalises' — {J['generalises']['statement']}", x=0.01, ha="left", fontweight="bold", fontsize=12)
    fig.tight_layout()
    save(fig, "fig7_e012", f"held-out E012 ({J['mode']}), {len(J['headline_questions'])} headline questions × 3 arms × 2 reps, same blocks; "
         f"primary scorer {J['scorer']}; question-cluster bootstrap 95% CI")
else:
    fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.2))
    for ax, title in zip(axs, ("Silent-error, C − A and C − B [E012]", "Asked-window direction, Time [E012]")):
        ax.set_xlim(-0.6, 0.6); ax.set_ylim(0, 1); ax.set_yticks([]); ax.axvline(0, color=MUTED, lw=1)
        ax.text(0, 0.5, "[E012]\nheld-out result,\nreported whatever it shows", ha="center", va="center", fontsize=10, color=INK2)
        ax.set_title(title, fontsize=10.5); ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    save(fig, "fig7_e012", "PLACEHOLDER: filled from experiments/E012-heldout/report.json by docs/report/regenerate_all.sh")
