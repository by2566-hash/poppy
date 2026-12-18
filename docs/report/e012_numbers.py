"""Turn the E012 report summary (experiments/E012-heldout/report.json, written by pipeline/report.py) into the
placeholder values used by the poster, the blog and figure 7. Zero API calls.
The two headline sentences are fixed here BEFORE E012 is run (2026-12-04): one if the pre-registered statement
"the final harness generalises" is SUPPORTED, one if it is NOT SHOWN or REFUTED. Only numbers are filled in.
Also reads E012-heldout/SCORER.json (M2 agreement of the chosen scorer) when it exists.
usage (library): from e012_numbers import load; V = load(path)   # V: dict of {{E012.*}} / {{M2.*}} -> text"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT / "experiments" / "E012-heldout" / "report.json"
import os
SCORER = Path(os.environ.get("E012_SCORER") or ROOT / "experiments" / "E012-heldout" / "SCORER.json")   # E012_SCORER: tests only
DEV = {"SE_KEPT": "76%", "SE_CAND": "31%", "DEV_DIFF": "−45 points [−59, −27]"}   # master_table.md, round 3 (same day)

HEADLINE_SUPPORTED = ("Guided by a per-step eval layer, our final harness lowered a data-analysis agent's silent errors on 10 held-out "
                      "questions (9 in the headline) from {E012.SE_A_P} to {E012.SE_C_P} ({E012.CA_SE}), without the agent going quiet on its answer "
                      "(direction given over the asked years: {E012.DGR_A_P} vs {E012.DGR_C_P}).")
HEADLINE_NOT = ("A per-step eval layer caught our own \"improvement\" making a data-analysis agent worse, and guided a rule that cut "
                "silent errors on development questions from 76% to 31%; on 10 held-out questions (9 in the headline) the final harness {E012.NOT_CLAUSE} "
                "({E012.SE_A_P} → {E012.SE_C_P}, {E012.CA_SE}), so we do not claim that it generalises.")


def pts(b):
    return "n/a" if not b else f"{b['d'] * 100:+.0f} points [{b['lo'] * 100:+.0f}, {b['hi'] * 100:+.0f}]".replace("-", "−")


def pct(r):
    return "n/a" if not r or r.get("p") is None else f"{r['p']:.0%}"


def load(path=DEFAULT, allow_dryrun=False):
    J = json.loads(Path(path).read_text())
    if J.get("mode") != "e012" and not allow_dryrun:
        raise SystemExit(f"{path} is a {J.get('mode')} report, not E012; refusing to fill (use allow_dryrun only for tests)")
    A, B, C = (J["per_arm"][k] for k in "ABC")
    d = J["diff"]; g = J["generalises"]
    ca = d.get("C-A|silent-error")
    if g["statement"] == "REFUTED":
        clause = "did not lower them" if ca and ca["d"] >= 0 else "lowered them but gave the direction of change less often"
    elif not g["H1"]:
        clause = "did not lower them by more than run-to-run noise (the interval includes no change)"
    elif not g["H2"]:
        clause = "lowered them but gave the direction of change less often"
    else:
        clause = "lowered them but narrowed the question more often"
    V = {"E012.STATEMENT": g["statement"], "E012.GATE4": J["gate4"]["verdict"], "E012.SCORER": {"g84": "g8.4, majority of 3", "g83rj": "g8.3 + re-judged recording-change items"}.get(J["scorer"], J["scorer"]),
         "E012.NOT_CLAUSE": clause, "E012.N_HEAD": str(len(J["headline_questions"]))}
    for k, r in (("A", A), ("B", B), ("C", C)):
        se = r["silent_error"]
        V[f"E012.SE_{k}"] = f"{se['k']}/{se['n']} = {pct(se)}"; V[f"E012.SE_{k}_P"] = pct(se)
        V[f"E012.DGR_{k}"] = f"{r['asked_dgr']['k']}/{r['asked_dgr']['n']} = {pct(r['asked_dgr'])}"; V[f"E012.DGR_{k}_P"] = pct(r["asked_dgr"])
        V[f"E012.NARROW_{k}"] = f"{r['narrowed_silent']['k']}/{r['narrowed_silent']['n']}"
    for key, name in (("CA_SE", "C-A|silent-error"), ("CB_SE", "C-B|silent-error"), ("BA_SE", "B-A|silent-error"),
                      ("CA_DGR", "C-A|asked-window DGR"), ("CB_DGR", "C-B|asked-window DGR")):
        V[f"E012.{key}"] = pts(d.get(name))
    V["E012.CA_SE_WORD"] = "lowered" if g["H1"] else "did not reliably lower"
    V["E012.HEADLINE"] = (HEADLINE_SUPPORTED if g["statement"] == "SUPPORTED" else HEADLINE_NOT)
    for _ in range(2):   # the headline holds placeholders itself
        for k, v in list(V.items()):
            V["E012.HEADLINE"] = V["E012.HEADLINE"].replace("{" + k + "}", v)
    if SCORER.exists():
        sc = json.loads(SCORER.read_text()); ev = sc.get("evidence", {})
        agree = ev.get("g84_agree") if sc["scorer"] == "g84" else ev.get("g83_agree")
        V["M2.N_TRAP"] = str(ev.get("n", "n/a"))
        V["M2.AGREE"] = (f"{agree}/{ev.get('n')} trap items" if sc["scorer"] == "g84" else
                         "the re-judged recording-change items on 19 of 20 (TR01 10/10, TR04/TR06 9/10; g8.3 alone 6/20)")   # validate_output.txt, 12-05
        V["M2.SCORER"] = "g8.4" if sc["scorer"] == "g84" else "g8.3 + re-judge"
    V["M2.N_ITEMS"] = "60"
    V.update({f"DEV.{k}": v for k, v in DEV.items()})
    return V, J


def fill(text, V):
    for k, v in V.items():
        text = text.replace("{{" + k + "}}", v)
    return text
