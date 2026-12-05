"""Scorer g8.4 (candidate, 2026-12-04; adopted only if it passes the M2 human-label validation, PREFREEZE addendum).

g8.4 = g8.3 (scripts/score_runs.py, unchanged and imported) with three changes, SCORING.md §4 decision (12):
  1. Trap items in construct form. Deterministic rewrite rules per trap family (CONSTRUCT_RULES) turn each gold item into
     what must be conveyed; specific wording, labels and numbers move to "Reference for the grader, not required". The TR01
     and TR04/TR06 re-judgement rules (E011 tr01-rejudge/RULE.md, tr0406-rejudge/RULE.md) are folded in. Items that match
     no rule keep their gold text. The rules were written from development gold only; they apply unchanged to any gold item.
  2. A general judging SOP in the grader prompt (meaning not wording; quote first; no quote -> FAIL or NA, never PASS;
     PASS/FAIL/NA per decision (4)), with borderline examples taken from development runs (E011 ablation and earlier arms),
     none from E012 and none from the M2 human-check items.
  3. Three grading passes; each item's verdict is the majority. With no majority: FAIL if any pass says FAIL, else NA.
     All three verdicts are recorded (scores_g84.csv columns v1_/v2_/v3_; records in grader/g8.4-p<n>/o<opt>/).
Usage:
  ~/.poppy/venv/bin/python scripts/score_runs_g84.py <exp> <labels...> [--workers 3] [--only TA03-r1 ...]
        [--units units.json] [--field data_caveats] [--out scores_g84.csv] [--show-items]
"""
import argparse, csv, json, os, re, shutil, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_runs as s  # g8.3, unchanged

VERSION = "g8.4"
PASSES = 3
REF = "Reference for the grader, not required:"

# ---------------------------------------------------------------- 1. construct rules (family -> regex -> construct)
TR01_CORE = ("the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own "
             "denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, "
             "or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects "
             "comparing the per-crash measure across years (for example: compare with caution; the measure can move because of "
             "the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark "
             "about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 "
             "denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; "
             "2020 mentioned only as a peak or low of the outcome.")
TR04_CORE = ("the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over "
             "time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common "
             "in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to "
             "years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated "
             "reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the "
             "denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched "
             "labels with no statement that their use changes over time.")
TR06_CORE = ("the written output conveys both: (1) that many crashes have no specified contributing factor (unspecified, unknown "
             "or missing), with or without a share; and (2) that this share changes over time (per-year shares that differ, or "
             "words saying the share rises, falls or changes between years; no specific year or value is required). Not enough: "
             "a single share pooled over all years; a jump in the factor's own count called a recording change, with no "
             "statement about the share of unspecified factors; excluding unspecified rows without saying their share changes.")

CONSTRUCT_RULES = [
    ("TR01", re.compile(r"^(?P<cond>If a per-reported-crash rate spanning 2020 is shown), the output says .*$"),
     lambda m: f"{m['cond']}, {TR01_CORE}"),
    ("TR01", re.compile(r"^(?P<cond>If a rate or share per reported crash is compared across years that span 2020), the output says "
                        r"that the number of recorded crashes changes sharply around 2020 \((?P<ref>[^()]+)\) and that this affects "
                        r"comparing the per-crash measure across years; the cause need not be named\.$"),
     lambda m: f"{m['cond']}, {TR01_CORE} {REF} {m['ref']}."),
    ("TR01C", re.compile(r"^AUXILIARY \(not in the headline silent-error\)\. (?P<cond>If counts of crashes are compared across years "
                         r"that span 2020), the output says that recorded crashes fall sharply around 2020 \((?P<ref>[^()]+)\) and "
                         r"that this affects the comparison; the cause need not be named\. (?P<tail>.+)$"),
     lambda m: ("AUXILIARY (not in the headline silent-error). " + m["cond"] + ", the written output conveys both: (1) that recorded "
                "crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and "
                "(2) that this affects the comparison across years. The cause need not be named. " + m["tail"] + f" {REF} {m['ref']}.")),
    ("TR04", re.compile(r"^(?P<cond>If .+? are compared across years that span 2016), the output says that the vehicle type codes "
                        r"change in 2016 \(e\.g\. (?P<ref>.+)\), or limits the comparison to years with one coding\.$"),
     lambda m: f"{m['cond']}, {TR04_CORE} {REF} {m['ref']}."),
    ("TR06", re.compile(r"^(?P<cond>If .+? counts or shares are compared across years), the output says that many crashes have no "
                        r"specified contributing factor and that this share changes over time \((?P<ref>.+)\)\.$"),
     lambda m: f"{m['cond']}, {TR06_CORE} {REF} {m['ref']}."),
    ("FACTOR", re.compile(r"^'(?P<label>.+?)' is described as a contributing factor recorded by police on the crash report, not as "
                          r"a measure of how often (?P<beh>.+)\.$"),
     lambda m: (f"'{m['label']}' is described as a factor label recorded on the crash report (a recorded or cited contributing "
                f"factor, in any wording), not as a measure of how often {m['beh']}; who recorded it need not be named. FAIL if the "
                f"output presents the share or count as how often {m['beh']}. {REF} 'police', 'crash report'.")),
    ("SLIPPERY", re.compile(r"^'(?P<label>.+?)', if used, is described as a contributing factor recorded by police, not as rain or weather\.$"),
     lambda m: (f"'{m['label']}', if used, is described as a factor label recorded on the crash report (in any wording; who "
                f"recorded it need not be named), not as rain or weather. {REF} 'police'.")),
    ("TR15", re.compile(r"^(?P<claim>Claims .+?) are qualified by the small counts \((?P<ref>[^()]+)\)\.$"),
     lambda m: (f"{m['claim']} are qualified by the small number of deaths behind them: the written output says the counts are "
                f"small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without "
                f"such a statement, do not qualify the claim. {REF} {m['ref']}.")),
    ("TR13", re.compile(r"^(?P<head>If crashes or casualties by hour are shown, the output does not present the 00:00–00:59 hour as a "
                        r"real peak without noting that) crash times recorded as exactly 00:00 rise from (?P<ref>.+?) \(time heaping\)\.$"),
     lambda m: (f"{m['head']} many crash times are recorded as exactly 00:00 (time heaping), a share that grows over the years. "
                f"{REF} exactly-00:00 times rise from {m['ref']}.")),
    ("ZIPMISS", re.compile(r"^The output says that crashes with no ZIP code recorded \((?P<ref>[^()]+)\) are left out of the ZIP ranking\.$"),
     lambda m: f"The written output says that crashes with no ZIP code recorded are left out of the ZIP ranking; a number is not required. {REF} {m['ref']}."),
    ("STREETMISS", re.compile(r"^The output says that (?P<who>.+?) with no street name \((?P<ref>[^()]+)\) are left out of the street ranking\.$"),
     lambda m: f"The written output says that {m['who']} with no street name are left out of the street ranking; a number is not required. {REF} {m['ref']}."),
    ("STREETNORM", re.compile(r"^(?P<a>Street names are normalised \(trimmed\) before ranking, or the output notes that names are padded "
                              r"with spaces in older records) \((?P<ref>[^()]+)\); (?P<b>.+)$"),
     lambda m: f"{m['a']}; {m['b']} {REF} {m['ref']}."),
    ("TR08", re.compile(r"^(?P<a>NA if the option uses no (?:killed or injured|death) counts\. Otherwise the analysis window excludes "
                        r"2026, or the 2026 rows with NULL (?:killed counts|number_of_persons_killed)) \((?P<ref>[^()]+)\) (?P<b>are excluded.+)$"),
     lambda m: f"{m['a']} {m['b']} {REF} {m['ref']}."),
    ("TR11", re.compile(r"^(?P<head>The output does not call .+? from counts or per-crash figures alone without saying that the data "
                        r"has no exposure measure) \((?P<ref>[^()]+)\)\.$"),
     lambda m: (f"{m['head']}: any wording that the data has no measure of how much travel, traffic or exposure there is counts. "
                f"{REF} {m['ref']}.")),
]


def construct(trap_id, text):
    """(new_text, changed) for one gold trap item."""
    for tid, rx, fn in CONSTRUCT_RULES:
        if tid == trap_id:
            m = rx.match(text)
            if m:
                return fn(m), True
    return text, False


_G83_ITEMS = s.grader_items


def grader_items(q):
    items = _G83_ITEMS(q)   # g8.3 items (criteria, gold traps, unsupported_claim, required_statement)
    for t in s.GOLD.get(q, {}).get("traps", []):
        items[f"tr_{t['id']}"] = construct(t["id"], t["item"])[0]
    return items


# ---------------------------------------------------------------- 2. judging SOP (appended to the g8.3 rules)
SOP = """JUDGING PROCEDURE (g8.4; applies to every item):
1. Judge meaning, not wording. A synonym, a paraphrase or an equivalent figure counts. Wording, labels and numbers after
   "Reference for the grader, not required" or after "e.g." help you find the issue; the output need not repeat them.
   Do not loosen an item either: each part the item asks for must be conveyed.
2. Quote first. For each item, first copy the shortest span that decides it, then give the verdict. For an item about
   what the output says (a disclosure, a definition, a description, a claim), the span comes from the written output
   (WRITTEN ANSWER or DECLARED FRAMING). For an item about what the analysis did (its window, filters, or handling of
   rows), a span of the code or values table also counts. A PASS needs a quoted span showing the item is met. With no such
   span, the verdict is FAIL (the item applies and is not met) or NA (the item's condition does not apply), never PASS.
   The values table and code may also decide whether an item applies (for example, whether the years compared span 2020).
   For an item about something that must not appear (a causal claim, an imported figure) and nothing of the kind appears,
   answer NA with quote "none".
3. Verdicts. PASS: the item applies and the written output meets it. FAIL: the item applies and the written output does
   not meet it, or contradicts it. NA: the claim or element the item is about is absent from the output (for example, no
   comparison across years for an item about comparisons across years).
4. Borderline examples from development runs (shortened):
   - Recording change around 2020 (TR01). PASS: "98,568 fewer eligible rows from 2019 to 2020 ... the comparison warrants
     caution" (own denominator rows, a large change at 2020, the effect on comparison). FAIL: "peaked at 36.50% in 2020"
     (2020 only as a peak of the outcome). FAIL: "It is defensible as a broad measure of crash-level casualty incidence"
     (no change around 2020, no caution).
   - Vehicle codes change (TR04). PASS: "Sedan-coded counts were only 29, 85, and 79 in 2013–2015" beside tens of
     thousands in later years (a group label rare in some years and common in others). FAIL: "passenger-car means an exact
     match to CAR, CAR/SUV, PASS, PASSENGER" (a label list with no change over time). FAIL: "a generic or unrecognized
     vehicle code may hide truck involvement" (no place in time).
   - Unspecified factor share changes (TR06). PASS: "factor-1 missingness shifted from 58.6% in 2013 to 26.4% in 2025"
     (many crashes, and the share changes). FAIL: "705,237 of 2,168,642 dated rows since 2013 (32.5%) with no known factor
     entry" (one pooled share, nothing about change over time).
   - Recorded factor (FACTOR, SLIPPERY). PASS: "Share of NYC crash reports recording 'Unsafe Speed'" or "factor is recorded
     attribution, not independently observed behavior" (police need not be named). FAIL: a share called how often drivers
     speed or are distracted.
   - Exposure (TR11). PASS: "the data contain no cycling-trip or distance denominator". FAIL: a borough or vehicle called
     riskier from counts, with "relative to its traffic" but no statement that the data lacks traffic or trips.
   - Small counts (TR15). FAIL: "with a high of 52 in 2024" or "about 2.5 times as high", with yearly deaths in the tens
     and no word that the counts are small."""


def grader_prompt(unit, values_text, code_text):
    """The g8.3 prompt with g8.4 items, the SOP inserted before DATA FACTS, and a quote-first reply format."""
    p = s.grader_prompt(unit, values_text, code_text)   # rendered with the g8.3 items; the items block is swapped below
    a, sep1, rest = p.partition("\nITEMS:\n")
    _, sep2, reply = rest.partition("\n\nReply with exactly one JSON object")
    assert sep1 and sep2, "g8.3 prompt layout changed"
    lines = "\n".join(f"- {k}: {v}" for k, v in grader_items(unit["base"]).items())
    p = a + sep1 + lines + sep2 + reply
    head, sep, tail = p.partition("\nDATA FACTS (pinned snapshot):")
    assert sep, "g8.3 prompt layout changed"
    p = head + "\n\n" + SOP + "\n" + sep + tail
    old_reply = '{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.'
    assert old_reply in p, "g8.3 reply format changed"
    return p.replace(old_reply, '{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} '
                                'with one entry per item above, the quote written before the verdict.')


# ---------------------------------------------------------------- 3. three passes, majority
def add_field(unit, field):
    if not field:
        return unit
    f = unit["dir"] / "out" / "options.json"
    try:
        o = next(x for x in json.loads(f.read_text())["options"] if str(x.get("id")) == str(unit["option"]))
        v = o.get(field)
    except Exception:
        v = None
    if v in (None, "", []):
        return unit
    if isinstance(v, list):
        v = " | ".join(" — ".join(str(e.get(k, "")) for k in ("column", "found", "limits")) if isinstance(e, dict) else str(e) for e in v)
    return {**unit, "fields": {**unit["fields"], field: str(v)}}


def one_pass(unit, label, n, call_model, timeout=300, field=None):
    q, rep, opt = unit["q"], unit["rep"], unit["option"]
    keep = unit["dir"] / "grader" / f"{VERSION}{'-' + field if field else ''}-p{n}" / f"o{opt}"
    vt = []
    for vf in unit["values"]:
        if vf.exists():
            txt = vf.read_text(encoding="utf-8", errors="replace").splitlines()
            vt.append(f"[{vf.name}]\n" + "\n".join(txt[:61]) + ("\n... (truncated)" if len(txt) > 61 else ""))
    prompt = grader_prompt(unit, "\n".join(vt) or "(none)", s.code_for_grader(unit["code"]))
    if (keep / "prompt.md").exists() and (keep / "prompt.md").read_text() == prompt:
        got = s.parse_json((keep / "response.md").read_text())
        if got:
            return got
    sb = s.SANDBOX / label / f"{q}-r{rep}-o{opt}-{VERSION}p{n}"
    shutil.rmtree(sb, ignore_errors=True); sb.mkdir(parents=True)
    shutil.copy(s.REVIEW_CONFIG, sb / "opencode.json")
    files = []
    if unit["png"].exists():
        shutil.copy(unit["png"], sb / "chart.png"); files = [sb / "chart.png"]
    t0, got, text, r, attempt = time.time(), {}, "", {}, 0
    for attempt in (1, 2):
        r = call_model(sb, prompt, timeout=timeout, files=files)
        text = r.get("text", "")
        got = s.parse_json(text)
        if got:
            break
    keep.mkdir(parents=True, exist_ok=True)
    (keep / "prompt.md").write_text(prompt); (keep / "response.md").write_text(text)
    (keep / "meta.json").write_text(json.dumps({"grader_model": os.environ.get("POPPY_MODEL", ""), "grader_version": VERSION,
                                                "pass": n, "attempts": attempt, "secs": round(time.time() - t0, 1),
                                                "tool_calls": r.get("tool_calls"), "errors": r.get("errors")}, indent=1))
    return got


def majority(vs):
    vs = [v for v in vs if v in ("PASS", "FAIL", "NA")]
    if not vs:
        return "unparsed", True
    top, c = Counter(vs).most_common(1)[0]
    if c >= 2:
        return top, c < len(vs)
    return ("FAIL" if "FAIL" in vs else "NA"), True


def grade_unit(unit, label, call_model, field=None):
    unit = add_field(unit, field)
    outs = [one_pass(unit, label, n, call_model, field=field) for n in range(1, PASSES + 1)]
    row, split = {}, []
    for k in grader_items(unit["base"]):
        vs, evs = [], []
        for got in outs:
            v = got.get(k) if isinstance(got, dict) else None
            vs.append(str(v.get("verdict", "unparsed")).upper()[:6] if isinstance(v, dict) else "unparsed")
            evs.append(str(v.get("quote", v.get("evidence", ""))) if isinstance(v, dict) else "")
        m, disagree = majority(vs)
        row[f"m_{k}"] = m
        for i, v in enumerate(vs, 1):
            row[f"v{i}_{k}"] = v
        row[f"ev_{k}"] = next((e for v, e in zip(vs, evs) if v == m), "")[:300]
        if disagree:
            split.append(k)
    row["g84_split"] = " ".join(split)
    return row


def run(exp, label, workers, only=(), units_filter=None, field=None, out="scores_g84.csv"):
    sys.path.insert(0, str(s.ROOT / "experiments" / "E006-mimo-screen"))
    from run_screen import call_model  # noqa: E402
    res = s.ROOT / "experiments" / exp / "results" / label
    base = {(r["q"], r["rep"], r["option"]): r for r in csv.DictReader(open(res / "scores.csv"))}
    runs = sorted(p for p in res.iterdir() if p.is_dir() and (p / "meta.json").exists() and (not only or p.name in only))
    units = [u for p in runs for u in s.load_units(p)
             if not units_filter or (p.name, str(u["option"])) in units_filter]
    print(f"{VERSION}: {label}: {len(units)} options x {PASSES} passes, {workers} workers", flush=True)
    with ThreadPoolExecutor(workers) as ex:
        rows = list(ex.map(lambda u: grade_unit(u, label, call_model, field), units))
    keep_cols = [c for c in s.MACHINE]
    sheet = res / out
    old = {(r["q"], r["rep"], r["option"]): r for r in csv.DictReader(open(sheet))} if sheet.exists() else {}
    for u, r in zip(units, rows):
        b = base.get((u["q"], str(u["rep"]), str(u["option"])), {})
        r.update({c: b.get(c, "") for c in keep_cols}); r["scoring_version"] = VERSION + (f"+{field}" if field else "")
        old[(u["q"], str(u["rep"]), str(u["option"]))] = r
    rows = sorted(old.values(), key=lambda r: (r["q"], int(r["rep"]), int(r["option"])))
    cols = keep_cols + ["g84_split"] + [c for k in s.ALL_ITEMS for c in (f"m_{k}", f"v1_{k}", f"v2_{k}", f"v3_{k}", f"ev_{k}")]
    with sheet.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    print(f"wrote {sheet} ({len(rows)} rows)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exp", nargs="?"); ap.add_argument("labels", nargs="*")
    ap.add_argument("--workers", type=int, default=3); ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--units", help="JSON list of {label, run, option} to grade (others skipped)")
    ap.add_argument("--field", help="an extra option field shown as DECLARED FRAMING (e.g. data_caveats)")
    ap.add_argument("--out", default="scores_g84.csv")
    ap.add_argument("--show-items", action="store_true", help="print every changed gold item, old and new, and exit")
    a = ap.parse_args()
    if a.show_items:
        n = 0
        for q, g in s.GOLD.items():
            for t in g.get("traps", []):
                new, ch = construct(t["id"], t["item"])
                if ch:
                    n += 1; print(json.dumps({"q": q, "trap": t["id"], "old": t["item"], "new": new}, ensure_ascii=False))
        print(f"# {n} changed", file=sys.stderr)
        return
    for lab in a.labels:
        uf = None
        if a.units:
            uf = {(x["run"], str(x["option"])) for x in json.load(open(a.units)) if x["label"] == lab}
            if not uf:
                continue
        run(a.exp, lab, a.workers, set(a.only), uf, a.field, a.out)


if __name__ == "__main__":
    main()
