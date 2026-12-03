"""Diagnostic only (E011 timeout investigation, 2026-11-19): one full K1 run on the frozen v4 prompt with OpenCode
snapshots disabled. Everything else is the real arm-D harness: this script calls run_pilot.run_enumerate itself
(same prep, PILOT_STEPS=50, free k, prompt rendering, call_model with done=enumerate_done, TIMEOUT=600, meta.json).
The only intended change: run_pilot.prep is wrapped so the sandbox's opencode.json copy gets top-level "snapshot": false.
Not done here (run_pilot __main__ only): the runs/<label>.json summary; nothing is collected into results/.

Usage: ~/.poppy/venv/bin/python run_k1_nosnap.py
Writes: ./k1-nosnap/ (copies of the sandbox's events, stderr, prompt, config, outputs, meta, ps/git samples, check.json)
"""
import json, os, shutil, subprocess, sys, time
from datetime import datetime
from pathlib import Path

os.environ.update(POPPY_EXP="E011-generalisation", POPPY_QSET="pilot", POPPY_MODEL="openai/gpt-6-luna",
                  PILOT_K="0", PILOT_STEPS="50", PILOT_CONCURRENCY="1")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_ab  # noqa: E402  (imports run_pilot; GitSampler, cpu_secs, snapshot_repo)
run_pilot = run_ab.run_pilot

LABEL = f"D-v2-plan4-ACB-kfree-openai-gpt-6-luna-{datetime.now():%m%d}-diag-nosnap"
Q, REP, K = "K1", 1, 0
PF = run_pilot.HERE / "prompts" / "D_enumerate.v2-plan4-ACB.md"
REF_PROMPT = run_pilot.SANDBOX / "D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1119-envcheck2" / "K1-r1" / "prompt.md"
OUT = HERE / "k1-nosnap"

_orig_prep = run_pilot.prep
def prep_nosnap(sb, config):
    _orig_prep(sb, config)
    cfg = json.loads((sb / "opencode.json").read_text()); cfg["snapshot"] = False
    (sb / "opencode.json").write_text(json.dumps(cfg, indent=2))
run_pilot.prep = prep_nosnap


def ps_lines(key):
    out = subprocess.run(["ps", "-axo", "pid=,ppid=,etime=,%cpu=,command="], capture_output=True, text=True).stdout
    return [l.strip()[:300] for l in out.splitlines() if key in l and "run_k1_nosnap" not in l and " ps -axo" not in l]


def main():
    sb = run_pilot.SANDBOX / LABEL / f"{Q}-r{REP}"
    assert not sb.exists(), f"{sb} exists; use a new label"
    assert run_pilot.MODEL == "openai/gpt-6-luna" and run_pilot.QS[Q]
    # The rendered prompt must be byte-identical to the envcheck2 control's.
    prompt = PF.read_text().format(dictionary=run_pilot.DATA_DICTIONARY, question=run_pilot.QS[Q]["text"],
                                   k="as many as a careful analyst would consider defensible, and no more (usually two to five)")
    assert prompt == REF_PROMPT.read_text(), "rendered prompt differs from envcheck2's prompt.md"
    sampler = run_ab.GitSampler(sb); sampler.start()
    print(f"{datetime.now():%T} start {LABEL} sb={sb}", flush=True)
    t0 = time.time()
    meta = run_pilot.run_enumerate((LABEL, Q, REP, PF, K))
    wall = round(time.time() - t0, 1)
    sampler.stop = True; sampler.join()
    time.sleep(3)
    leftovers = ps_lines(str(sb))
    OUT.mkdir(exist_ok=True)
    for f in ("events.jsonl", "stderr.log", "prompt.md", "opencode.json", "meta.json", "response.md"):
        if (sb / f).exists():
            shutil.copy2(sb / f, OUT / f)
    shutil.copytree(sb / "out", OUT / "out", dirs_exist_ok=True)
    (OUT / "git_samples.jsonl").write_text("".join(json.dumps(x) + "\n" for x in sampler.samples))
    mpl = sb / ".mpl"
    check = {"label": LABEL, "sandbox": str(sb), "wall_secs_runner": wall,
             "config_snapshot_key": json.loads((sb / "opencode.json").read_text()).get("snapshot", "<absent>"),
             "events_with_snapshot_hash": sum(1 for l in (sb / "events.jsonl").read_text().splitlines()
                                              if l.strip() and json.loads(l).get("type") in ("step_start", "step_finish")
                                              and json.loads(l).get("part", {}).get("snapshot")),
             "snapshot_repo": run_ab.snapshot_repo(sb),
             "snapshot_dir_exists": (sb / ".ocdata" / "opencode" / "snapshot").exists(),
             "git_samples": len(sampler.samples), "git_distinct_pids": len({x["pid"] for x in sampler.samples}),
             "mpl_cache_files": sorted(p.name for p in mpl.iterdir()) if mpl.exists() else None,
             "leftover_processes_3s_after": leftovers,
             "rendered_prompt_matches_envcheck2": True, "meta_complete": meta.get("complete")}
    (OUT / "check.json").write_text(json.dumps(check, indent=1))
    print(f"{datetime.now():%T} end complete={meta.get('complete')} secs={meta.get('secs')} steps={meta.get('steps')} "
          f"snap_hashes={check['events_with_snapshot_hash']} repo={check['snapshot_repo'].get('exists')} "
          f"leftovers={len(leftovers)}", flush=True)


if __name__ == "__main__":
    main()
