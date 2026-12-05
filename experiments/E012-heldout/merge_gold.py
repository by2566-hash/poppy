#!/usr/bin/env python3
"""Append the E012 gold entries to the canonical standard, just before E012 is run (PROTOCOL.md F3; FROZEN.md 2026-12-03:
"the 10 entries are appended in the way merge_gold.py did it, and a new hash is recorded").
Same method as E011-generalisation/gold-draft/merge_gold.py: existing entries are copied unchanged, new entries appended,
written with json.dumps(indent=1). Checks, all before writing:
  - the canonical file's sha256 equals --expect-canon (default: 10cc66ce…, the hash recorded on 2026-12-03);
  - the new file's sha256 equals --expect-new (default: eebf5691…, E012 gold-draft as frozen on 2026-12-03);
  - no entry id is in both; after writing, every old entry reads back unchanged and the count is old + new.
Prints sha256 before and after, and appends one line to merge_gold.log next to the canonical file. Never prints gold content.
--canon/--new let the test (pipeline/test_merge_gold.py) run it on copies with dev gold only.
usage (E012 day only, after Bo's go): python3 experiments/E012-heldout/merge_gold.py"""
import argparse, datetime, hashlib, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

ap = argparse.ArgumentParser()
ap.add_argument("--canon", default=str(ROOT / "experiments" / "E007-pilot-prompts" / "gold_readings.json"))
ap.add_argument("--new", default=str(HERE / "gold-draft" / "gold_readings.json"))
ap.add_argument("--expect-canon", default="10cc66cee46f918f0a950228d7e53b8c6a7be3b02334ae91c91ee78128ef7845")
ap.add_argument("--expect-new", default="eebf5691ad49b1966720ca637dd398e41581f2c6813cc37b6cf1cdf9db7284d4")
ap.add_argument("--check-only", action="store_true", help="run every check, write nothing")
a = ap.parse_args()
canon_p, new_p = Path(a.canon), Path(a.new)
before = sha(canon_p)
print(f"canonical before: {before}")
if before != a.expect_canon:
    sys.exit(f"STOP: canonical sha256 is not the expected {a.expect_canon[:8]}… (already merged, or edited since)")
if sha(new_p) != a.expect_new:
    sys.exit(f"STOP: new gold sha256 {sha(new_p)[:8]}… is not the frozen {a.expect_new[:8]}…")
canon, new = json.loads(canon_p.read_text()), json.loads(new_p.read_text())
both = set(canon) & set(new)
if both:
    sys.exit(f"STOP: {len(both)} entry ids are in both files: {sorted(both)}")
if not new or not all(isinstance(v, dict) and "traps" in v for v in new.values()):
    sys.exit("STOP: new file is empty or an entry has no 'traps'")
out = dict(canon); out.update(new)
if a.check_only:
    print(f"check-only: would merge {len(canon)} + {len(new)} = {len(out)} entries; nothing written"); sys.exit(0)
canon_p.write_text(json.dumps(out, indent=1))
back = json.loads(canon_p.read_text())
assert all(back[k] == canon[k] for k in canon) and all(back[k] == new[k] for k in new) and len(back) == len(canon) + len(new)
after = sha(canon_p)
print(f"merged: {len(canon)} + {len(new)} = {len(back)} entries; existing entries unchanged")
print(f"canonical after:  {after}   <- record in E007-pilot-prompts/FROZEN.md and E012-heldout/PREREG.md")
with open(canon_p.with_name("merge_gold.log"), "a") as f:
    f.write(f"{datetime.datetime.now().isoformat(timespec='seconds')} {new_p} -> {canon_p.name}: {before} -> {after} ({len(canon)}+{len(new)})\n")
