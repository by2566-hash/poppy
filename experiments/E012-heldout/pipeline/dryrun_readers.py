"""Dry run only (E012_MODE=dryrun): stand-in reader files for the four judging sets, so finalize.py and report.py can be
tested end to end with no new labelling. Reader 1 = the real dev label of that option where one exists (E011 re-judge,
round-3 readers, E011 DG-1, round-3 fidelity); otherwise a SYNTHETIC label (g8.3 verdict, or FULL/no for fidelity).
Reader 2 = reader 1 with one item flipped per set, to exercise the disagreement path; settled.json then restores the
reader-1 label. Prints how many labels per set are synthetic. Never used for E012."""
import csv, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import config as C
assert C.MODE == "dryrun", "dry run only"
E = C.ROOT / "experiments" / "E011-generalisation"
W = C.WORK


def fin(keyf, finf, keyfn):
    f = json.load(open(E / finf))
    return {keyfn(k): f[k["item_id"]] for k in json.load(open(E / keyf)) if k["item_id"] in f}


rj01 = {**fin("tr01-rejudge/unblind/key.json", "tr01-rejudge/final_labels.json", lambda k: (k["label"], k["run"], str(k["option"]))),
        **fin("round3/unblind/key_tr01.json", "round3/final_tr01.json", lambda k: (k["label"], k["run"], str(k["option"])))}
rj46 = {**fin("localise/tr0406-earlier/unblind/key.json", "localise/tr0406-earlier/final_labels.json", lambda k: (k["label"], k["run"], str(k["option"]), k["trap"])),
        **fin("round3/unblind/key_tr0406.json", "round3/final_tr0406.json", lambda k: (k["label"], k["run"], str(k["option"]), k["trap"]))}
dv = {"Dv2": C.ARMS["A"]}
dg = {**{(dv[k["arm"]], k["run"], str(k["option"])): v for k, v in
         ((k, json.load(open(E / "metric-dg1/e011/final_labels.json")).get(k["item_id"])) for k in json.load(open(E / "metric-dg1/e011/unblind/key.json")))
         if k["arm"] in dv and v},
      **fin("round3/unblind/key_dg1.json", "round3/final_dg1.json", lambda k: (k["label"], k["run"], str(k["option"])))}
qf = fin("metric-fidelity/unblind/key_r3.json", "metric-fidelity/final_r3.json", lambda k: (k["label"], k["run"], str(k["option"])))
settled, synth = {}, {}
for name, cols, files in (("tr01", ["item_id", "label", "elem1", "elem2", "confidence", "quote", "note"], "tr01_reader"),
                          ("tr0406", ["item_id", "trap", "label", "basis", "confidence", "quote", "note"], "tr0406_reader"),
                          ("dg1", ["item_id", "label_answer", "label_full", "confidence", "reason"], "dg1_labeller"),
                          ("fid", ["item_id", "window_used", "qf", "answer_flags_window", "direction_full_span", "confidence", "quote"], "fid_labeller")):
    key = json.load(open(W / "unblind" / f"key_{name}.json"))
    r1, n_syn = [], 0
    for k in key:
        kk = (k["label"], k["run"], str(k["option"]))
        if name == "tr01":
            v = rj01.get(kk); n_syn += v is None; r1.append({"item_id": k["item_id"], "label": v or k["g83"], "confidence": "high", "note": "dryrun"})
        elif name == "tr0406":
            v = rj46.get(kk + (k["trap"],)); n_syn += v is None
            r1.append({"item_id": k["item_id"], "trap": k["trap"], "label": v or k["g83"], "confidence": "high", "note": "dryrun"})
        elif name == "dg1":
            v = dg.get(kk); n_syn += v is None
            r1.append({"item_id": k["item_id"], "label_answer": v or "STATED", "label_full": v or "STATED", "confidence": "high", "reason": "dryrun"})
        else:
            v = qf.get(kk); n_syn += v is None
            v = v or {"window_used": "2013-2025", "qf": "FULL", "answer_flags_window": "no", "direction_full_span": "no"}
            r1.append({"item_id": k["item_id"], **{c: v.get(c, "") for c in ("window_used", "qf", "answer_flags_window", "direction_full_span")}, "confidence": "high"})
    r2 = [dict(r) for r in r1]
    if r2:
        c = {"tr01": "label", "tr0406": "label", "dg1": "label_answer", "fid": "qf"}[name]
        flip = {"PASS": "FAIL", "FAIL": "PASS", "STATED": "WITHHELD", "VALUES_ONLY": "STATED", "WITHHELD": "STATED", "NOT_APPLICABLE": "STATED",
                "FULL": "NARROWED_SILENT", "NARROWED_SILENT": "FULL", "NARROWED_DISCLOSED": "FULL"}
        r2[0][c] = flip.get(r2[0][c], "PASS")
        settled[f"{name}:{r1[0]['item_id']}"] = ({x: r1[0][x] for x in ("window_used", "qf", "answer_flags_window", "direction_full_span")}
                                                  if name == "fid" else r1[0][c])
    for n, rows in ((1, r1), (2, r2)):
        with open(W / f"{files}{n}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    synth[name] = f"{n_syn}/{len(key)}"
json.dump(settled, open(W / "settled.dryrun.json", "w"), indent=1)
print("synthetic labels per set (no dev label exists for that option):", synth)
