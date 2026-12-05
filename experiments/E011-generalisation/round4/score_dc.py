"""Round 4 primary view (ROUND4.md): g8.3 with the option's `data_caveats` passed as one more DECLARED FRAMING line.
scripts/score_runs.py is imported and unchanged (template, items, model, rules). Records: grader/g8.3dc-p1/; sheet: scores_dc.csv.
An option without the field renders the byte-identical g8.3 prompt, so its g8.3 verdict is reused (REUSE_FROM = g8.3).
usage: set -a; source .env; set +a; POPPY_MODEL=openai/gpt-6-luna ~/.poppy/venv/bin/python \
       experiments/E011-generalisation/round4/score_dc.py <label> [<label> ...]"""
import json, sys
from pathlib import Path
E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E.parents[1] / "scripts"))
import score_runs as s

FIELD = "data_caveats"
s.GRADER_VERSION = "g8.3dc"
s.REUSE_FROM = ("g8.3",)
_load, _write = s.load_units, s.write_sheet


def field_text(run_dir, opt):
    try:
        o = next(x for x in json.loads((run_dir / "out" / "options.json").read_text())["options"] if str(x.get("id")) == str(opt))
    except Exception:
        return ""
    v = o.get(FIELD)
    if v in (None, "", []):
        return ""
    if isinstance(v, list):
        return " | ".join(" — ".join(str(e.get(k, "")) for k in ("column", "found", "limits")) if isinstance(e, dict) else str(e) for e in v)
    return str(v)


def load_units(run_dir):
    us = _load(run_dir)
    for u in us:
        t = field_text(run_dir, u["option"])
        if t:
            u["fields"] = {**u["fields"], FIELD: t}
    return us


s.load_units = load_units
s.write_sheet = lambda p, rows: _write(p.with_name("scores_dc.csv"), rows)

if __name__ == "__main__":
    for lab in sys.argv[1:]:
        s.score("E011-generalisation", lab, set(), True, 3)
